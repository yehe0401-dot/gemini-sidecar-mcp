import ctypes
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import simpledialog
import winsound
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
import winreg

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

SCRIPT_PATH = os.path.abspath(__file__)
BASE_DIR = os.path.dirname(SCRIPT_PATH)
STATUS_JSON = os.path.join(BASE_DIR, "status.json")
STATUS_TXT = os.path.join(BASE_DIR, "status.txt")
CONFIG_FILE = os.path.join(BASE_DIR, "hud_config.json")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "GeminiSidecarHUD"
HTTP_PORT = int(os.environ.get("SIDECAR_HUD_PORT", "19527"))
LOOP_WARN_SEC = int(os.environ.get("SIDECAR_LOOP_WARN_SEC", "300"))
CREATE_NO_WINDOW = 0x08000000
MAX_ROWS = 10

STATES = {
    "running": {"label": "运行中",   "color": "#38BDF8", "row_bg": "#0F1E33", "timed": True},
    "auth":    {"label": "需授权",   "color": "#F59E0B", "row_bg": "#2B1806", "timed": True},
    "warn":    {"label": "超时预警", "color": "#FB7185", "row_bg": "#3B0A16", "timed": True},
    "success": {"label": "成功",     "color": "#22C55E", "row_bg": "#082415", "timed": False},
    "failed":  {"label": "失败",     "color": "#EF4444", "row_bg": "#2B0B0B", "timed": False},
}

ALIAS = {
    "running": "running", "运行中": "running", "run": "running", "working": "running",
    "success": "success", "成功": "success", "ok": "success", "done": "success", "completed": "success",
    "failed": "failed",   "失败": "failed",   "error": "failed", "fail": "failed",
    "auth": "auth",       "需要授权": "auth", "需授权": "auth", "permission": "auth", "wait": "auth",
}

PS_WATCHER = r'''
param([int]$ParentPid)
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
try { [System.Diagnostics.Process]::GetCurrentProcess().PriorityClass = 'BelowNormal' } catch {}
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinFg {
    [DllImport("user32.dll")]
    public static extern IntPtr GetForegroundWindow();
}
"@

$root = [System.Windows.Automation.AutomationElement]::RootElement
$winCond = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ClassNameProperty, "Chrome_WidgetWin_1"
)

$cBtn = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::Button
)
$cTab = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::TabItem
)
$cLink = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::Hyperlink
)
$descCond = New-Object System.Windows.Automation.OrCondition($cBtn, $cTab, $cLink)

$stopWords = @(
    "Google Gemini", "Gemini", "新标签页", "New chat", "New Tab",
    "发起新对话", "库", "已安排", "学生", "更多", "全部",
    "新建笔记本", "设置和帮助", "升级", "Upgrade",
    "Activity", "Help", "Settings", "Gems", "探索 Gem"
)

function Clean-GeminiTitle([string]$raw) {
    if (-not $raw) { return "" }
    $t = $raw.Trim()
    $t = $t -replace '\s*-\s*(Google Chrome|Microsoft Edge|Brave|Chromium|Vivaldi).*$', ''
    $t = $t -replace '\s*-\s*正在播放音频.*$', ''
    $t = $t -replace '\s*-\s*Audio playing.*$', ''
    $t = $t -replace '\s*-\s*Google Gemini.*$', ''
    $t = $t -replace '^Google Gemini\s*-\s*', ''
    $t = $t.Trim()
    if (-not $t -or ($t -in $stopWords) -or ($t -match '^Gemini\s*#\d+$')) {
        return ""
    }
    return $t
}

$mem = @{}
$lastGeminiTitleByHwnd = @{}

while ($true) {
    Start-Sleep -Milliseconds 750
    if ($ParentPid -gt 0 -and -not (Get-Process -Id $ParentPid)) { break }

    $fgHwnd = [int64][WinFg]::GetForegroundWindow()
    $wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, $winCond)

    foreach ($w in $wins) {
        $rawName = $w.Current.Name
        if (-not $rawName) { continue }
        $hwnd = [int64]$w.Current.NativeWindowHandle
        $winRect = $w.Current.BoundingRectangle

        $els = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, $descCond)

        # Strictly verify this browser window hosts a Gemini tab
        $hasGeminiTab = ($rawName -match "Google Gemini|Gemini")
        $geminiTabTitles = @()
        if (-not $hasGeminiTab) {
            foreach ($el in $els) {
                if ($el.Current.ControlType -eq [System.Windows.Automation.ControlType]::TabItem) {
                    $tn = $el.Current.Name
                    if ($tn -and ($tn -match "Google Gemini|Gemini")) {
                        $hasGeminiTab = $true
                        break
                    }
                }
            }
        }

        if (-not $hasGeminiTab) { continue }

        $foundAuth = $false
        $foundStop = $false
        $sidebarChats = @()

        foreach ($el in $els) {
            $ct = $el.Current.ControlType
            $nm = $el.Current.Name
            if (-not $nm) { continue }

            if ($ct -eq [System.Windows.Automation.ControlType]::Button) {
                if ($el.Current.IsOffscreen) { continue }
                if ($nm -match "^(始终允许|允许一次|允许|授权|确认执行|Allow|Always allow|Approve|Authorize|Grant)$") {
                    $foundAuth = $true
                }
                elseif ($nm -match "(停止生成|停止回答|Stop generating|Stop response|^Stop$)") {
                    $foundStop = $true
                }
            }
            elseif ($ct -eq [System.Windows.Automation.ControlType]::TabItem) {
                if ($nm -match "Google Gemini|Gemini") {
                    $ctitle = Clean-GeminiTitle $nm
                    if ($ctitle) {
                        $geminiTabTitles += $ctitle
                    }
                }
            }
            elseif ($ct -eq [System.Windows.Automation.ControlType]::Hyperlink) {
                if ($el.Current.IsOffscreen) { continue }
                $r = $el.Current.BoundingRectangle
                $relX = $r.X - $winRect.X
                $relY = $r.Y - $winRect.Y
                if ($relX -ge 8 -and $relX -le 330 -and $relY -ge 200 -and $relY -le 980 -and $r.Width -ge 40) {
                    $stitle = Clean-GeminiTitle $nm
                    if ($stitle -and $stitle.Length -ge 2 -and $stitle.Length -le 45) {
                        $sidebarChats += @{ title = $stitle; y = $relY }
                    }
                }
            }
        }

        # Sync top 10 recent chats from Gemini left sidebar in visual order
        $orderedSidebar = $sidebarChats | Sort-Object { $_.y }
        $rank = 0
        foreach ($sc in $orderedSidebar) {
            $rank++
            if ($rank -gt 10) { break }
            $key = $sc.title
            if (-not $mem.ContainsKey($key)) {
                $mem[$key] = @{
                    id         = $key
                    hwnd       = $hwnd
                    title      = $key
                    platform   = "Gemini"
                    state      = "success"
                    msg        = "Recent chat"
                    wasRunning = $false
                    idleCount  = 0
                    active     = $false
                    order      = $rank
                }
            } else {
                $mem[$key].hwnd = $hwnd
                $mem[$key].order = $rank
            }
        }

        # Sync open Gemini tabs inside the same window
        foreach ($gt in $geminiTabTitles) {
            if (-not $mem.ContainsKey($gt)) {
                $mem[$gt] = @{
                    id         = $gt
                    hwnd       = $hwnd
                    title      = $gt
                    platform   = "Gemini"
                    state      = "success"
                    msg        = "Open tab"
                    wasRunning = $false
                    idleCount  = 0
                    active     = $false
                    order      = 50
                }
            } else {
                $mem[$gt].hwnd = $hwnd
            }
        }

        # Update active chat title only when the active tab is Gemini
        $activeTitle = ""
        if ($rawName -match "Google Gemini|Gemini") {
            $activeTitle = Clean-GeminiTitle $rawName
            if ($activeTitle) {
                $lastGeminiTitleByHwnd[$hwnd] = $activeTitle
            }
        }
        if (-not $activeTitle -and $lastGeminiTitleByHwnd.ContainsKey($hwnd)) {
            $activeTitle = $lastGeminiTitleByHwnd[$hwnd]
        }

        if ($activeTitle) {
            if (-not $mem.ContainsKey($activeTitle)) {
                $mem[$activeTitle] = @{
                    id         = $activeTitle
                    hwnd       = $hwnd
                    title      = $activeTitle
                    platform   = "Gemini"
                    state      = "success"
                    msg        = "Active chat"
                    wasRunning = $false
                    idleCount  = 0
                    active     = ($hwnd -eq $fgHwnd)
                    order      = 0
                }
            }
            $entry = $mem[$activeTitle]
            $entry.hwnd = $hwnd
            $entry.active = ($hwnd -eq $fgHwnd)

            if ($foundAuth) {
                $entry.wasRunning = $true
                $entry.idleCount = 0
                $entry.state = "auth"
                $entry.msg = "Waiting for approval"
            }
            elseif ($foundStop) {
                $entry.wasRunning = $true
                $entry.idleCount = 0
                $entry.state = "running"
                $entry.msg = "Generating..."
            }
            elseif ($entry.wasRunning) {
                $entry.idleCount++
                if ($entry.idleCount -ge 3) {
                    $entry.wasRunning = $false
                    $entry.idleCount = 0
                    $entry.state = "success"
                    $entry.msg = "Completed"
                }
            }
        }
    }

    $list = @($mem.Values)
    $json = ConvertTo-Json -InputObject @{ sessions = $list } -Compress -Depth 4
    [Console]::Out.WriteLine($json)
    [Console]::Out.Flush()
}
'''


def format_duration(seconds: int) -> str:
    seconds = max(0, int(seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


def focus_window(hwnd: int):
    if not hwnd:
        return
    try:
        user32 = ctypes.windll.user32
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)
        user32.SetForegroundWindow(hwnd)
    except Exception:
        pass


PS_SWITCH_CHAT = r'''
param([int64]$TargetHwnd, [string]$TargetTitle)
$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$win = [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]$TargetHwnd)
if (-not $win -or -not $TargetTitle) { exit 0 }

$cTab = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::TabItem
)
$cLink = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::Hyperlink
)

# 1. Try matching an open Gemini tab first
$tabs = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $cTab)
foreach ($t in $tabs) {
    $nm = $t.Current.Name
    if ($nm -and $nm.IndexOf($TargetTitle, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
        $pat = $null
        if ($t.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$pat)) {
            $pat.Select()
            exit 0
        }
    }
}

# 2. Otherwise find the matching conversation hyperlink in Gemini's left sidebar and invoke it
$winRect = $win.Current.BoundingRectangle
$links = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $cLink)
foreach ($l in $links) {
    if ($l.Current.IsOffscreen) { continue }
    $nm = $l.Current.Name
    if (-not $nm) { continue }
    $r = $l.Current.BoundingRectangle
    $relX = $r.X - $winRect.X
    if ($relX -ge 8 -and $relX -le 340 -and $nm.IndexOf($TargetTitle, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
        $pat = $null
        if ($l.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$pat)) {
            $pat.Invoke()
            exit 0
        }
        $sel = $null
        if ($l.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$sel)) {
            $sel.Select()
            exit 0
        }
    }
}
'''


def switch_to_chat(hwnd: int, title: str):
    focus_window(hwnd)
    if not hwnd or not title or title.startswith("正在同步") or title.startswith("等待刷新"):
        return

    def _run():
        try:
            ps_file = os.path.join(tempfile.gettempdir(), "gemini_sidecar_switch_chat.ps1")
            if not os.path.exists(ps_file):
                with open(ps_file, "w", encoding="utf-8-sig") as f:
                    f.write(PS_SWITCH_CHAT)
            subprocess.Popen(
                [
                    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", ps_file,
                    "-TargetHwnd", str(hwnd),
                    "-TargetTitle", title,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
            )
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()


class TaskHUD:
    def __init__(self):
        self.lock = threading.Lock()
        self.boot_ts = time.time()
        self.sessions = {
            "default": {
                "id": "default",
                "hwnd": 0,
                "title": "正在同步 Gemini 对话...",
                "platform": "Gemini",
                "state": "success",
                "msg": "仅监测 Gemini 窗口",
                "start_ts": self.boot_ts,
                "frozen_elapsed": 0,
                "updated_at": self.boot_ts,
                "active": True,
                "order": 99,
            }
        }
        self.mtimes = {}
        self.blink = True
        self.auto_watch = True
        self.script_mtime = os.path.getmtime(SCRIPT_PATH)

        self.root = tk.Tk()
        self.root.title("Gemini Sidecar HUD")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.93)

        self.w = 356
        self.hdr_h = 28
        self.row_h = 29
        self.pad_b = 4
        self.cur_h = self.hdr_h + self.row_h + self.pad_b
        self.warn_min = max(0, LOOP_WARN_SEC // 60)
        x, y = self._load_config()
        self.root.geometry(f"{self.w}x{self.cur_h}+{x}+{y}")

        self.frame = tk.Frame(self.root, bg="#0B1220", highlightbackground="#334155", highlightthickness=1)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.hdr = tk.Frame(self.frame, bg="#111827")
        self.hdr.place(x=0, y=0, width=self.w - 2, height=self.hdr_h)

        self.hdr_var = tk.StringVar(value="📡 Gemini 最近对话 (1/10)")
        self.hdr_lbl = tk.Label(
            self.hdr, textvariable=self.hdr_var,
            font=("Microsoft YaHei UI", 8, "bold"), fg="#94A3B8", bg="#111827", anchor="w"
        )
        self.hdr_lbl.place(x=8, y=4, width=206, height=20)

        self.warn_btn = tk.Label(
            self.hdr, text=self._warn_label_text(),
            font=("Microsoft YaHei UI", 7, "bold"), fg="#FB7185" if self.warn_min > 0 else "#64748B",
            bg="#111827", cursor="hand2", anchor="e"
        )
        self.warn_btn.place(x=216, y=4, width=74, height=20)
        self.warn_btn.bind("<Button-1>", self._popup_warn_menu)

        self.clear_btn = tk.Label(
            self.hdr, text="清空列表",
            font=("Microsoft YaHei UI", 7), fg="#64748B", bg="#111827", cursor="hand2", anchor="e"
        )
        self.clear_btn.place(x=294, y=4, width=54, height=20)
        self.clear_btn.bind("<Button-1>", lambda _e: self._clear_finished())

        self.rows = []
        for i in range(MAX_ROWS):
            y_pos = self.hdr_h + i * self.row_h
            rf = tk.Frame(self.frame, bg="#0B1220", cursor="hand2")
            rf.place(x=2, y=y_pos, width=self.w - 6, height=self.row_h - 2)

            c = tk.Canvas(rf, width=12, height=12, bg="#0B1220", highlightthickness=0, cursor="hand2")
            c.place(x=8, y=7)
            oval = c.create_oval(2, 2, 10, 10, fill="#22C55E", outline="")

            idx_lbl = tk.Label(
                rf, text=f"{i+1}.", font=("Consolas", 8),
                fg="#64748B", bg="#0B1220", anchor="w", cursor="hand2"
            )
            idx_lbl.place(x=22, y=3, width=22, height=21)

            title_lbl = tk.Label(
                rf, text="", font=("Microsoft YaHei UI", 8, "bold"),
                fg="#E2E8F0", bg="#0B1220", anchor="w", cursor="hand2"
            )
            title_lbl.place(x=44, y=3, width=206, height=21)

            status_lbl = tk.Label(
                rf, text="", font=("Microsoft YaHei UI", 8, "bold"),
                fg="#22C55E", bg="#0B1220", anchor="e", cursor="hand2"
            )
            status_lbl.place(x=252, y=3, width=90, height=21)

            row_obj = {
                "frame": rf, "canvas": c, "oval": oval,
                "idx_lbl": idx_lbl, "title_lbl": title_lbl, "status_lbl": status_lbl,
                "sid": None, "hwnd": 0
            }
            for w in (rf, c, idx_lbl, title_lbl, status_lbl):
                w.bind("<Button-1>", lambda _e, idx=i: self._on_row_click(idx))
                w.bind("<Double-Button-1>", lambda _e, idx=i: self._reset_row_timer(idx))
                w.bind("<Button-3>", self._popup_menu)
            self.rows.append(row_obj)

        self._dx = self._dy = 0
        for w in (self.frame, self.hdr, self.hdr_lbl):
            w.bind("<ButtonPress-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)
            w.bind("<ButtonRelease-1>", lambda _e: self._save_config())
            w.bind("<Button-3>", self._popup_menu)

        self._build_menu()
        self._start_http()
        self._start_uia_watcher()
        self._tick()

    def _warn_label_text(self):
        return f"⏱ {self.warn_min}分预警" if self.warn_min > 0 else "⏱ 预警关"

    def _load_config(self):
        sw = self.root.winfo_screenwidth()
        dx, dy = max(20, sw - self.w - 28), 28
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                c = json.load(f)
            if "warn_min" in c:
                self.warn_min = max(0, int(c.get("warn_min", 5)))
            return int(c.get("x", dx)), int(c.get("y", dy))
        except Exception:
            return dx, dy

    def _save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(
                    {"x": self.root.winfo_x(), "y": self.root.winfo_y(), "warn_min": self.warn_min},
                    f,
                )
        except Exception:
            pass

    def _set_warn_min(self, minutes: int):
        self.warn_min = max(0, int(minutes))
        self.warn_btn.configure(
            text=self._warn_label_text(),
            fg="#FB7185" if self.warn_min > 0 else "#64748B",
        )
        with self.lock:
            for s in self.sessions.values():
                s["_warned"] = False
        self._save_config()

    def _prompt_custom_warn_min(self):
        val = simpledialog.askinteger(
            "超时红光预警设置",
            "请输入连续运行触发红光预警的分钟数（0 表示关闭预警）：",
            initialvalue=self.warn_min if self.warn_min > 0 else 5,
            minvalue=0,
            maxvalue=180,
            parent=self.root,
        )
        if val is not None:
            self._set_warn_min(val)

    def _popup_warn_menu(self, e):
        self.warn_menu.tk_popup(e.x_root, e.y_root)

    def _drag_start(self, e):
        self._dx = e.x_root - self.root.winfo_x()
        self._dy = e.y_root - self.root.winfo_y()

    def _drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def is_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as k:
                winreg.QueryValueEx(k, APP_NAME)
                return True
        except Exception:
            return False

    def toggle_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
                if self.is_autostart():
                    winreg.DeleteValue(k, APP_NAME)
                else:
                    exe = sys.executable.replace("python.exe", "pythonw.exe")
                    winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, f'"{exe}" "{SCRIPT_PATH}"')
        except Exception as e:
            self.upsert_session("default", "系统提示", "HUD", "failed", f"自启设置失败: {e}")
        self.autostart_var.set(self.is_autostart())

    def _build_menu(self):
        self.warn_menu = tk.Menu(self.root, tearoff=0)
        for m in (1, 2, 3, 5, 10, 15, 30):
            self.warn_menu.add_command(
                label=f"{m} 分钟触发红光预警" + (" (默认)" if m == 5 else ""),
                command=lambda mins=m: self._set_warn_min(mins),
            )
        self.warn_menu.add_separator()
        self.warn_menu.add_command(label="自定义分钟...", command=self._prompt_custom_warn_min)
        self.warn_menu.add_command(label="关闭超时预警", command=lambda: self._set_warn_min(0))

        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="清空已结束的历史对话", command=self._clear_finished)
        self.menu.add_cascade(label="⏱ 超时红光预警设置", menu=self.warn_menu)
        self.menu.add_separator()
        self.watch_var = tk.BooleanVar(value=True)
        self.menu.add_checkbutton(
            label="仅同步挂载 Gemini 的浏览器",
            variable=self.watch_var,
            command=lambda: setattr(self, "auto_watch", bool(self.watch_var.get()))
        )
        self.autostart_var = tk.BooleanVar(value=self.is_autostart())
        self.menu.add_checkbutton(label="开机自启", variable=self.autostart_var, command=self.toggle_autostart)
        self.menu.add_separator()
        self.menu.add_command(label="退出悬浮窗", command=self.root.destroy)

    def _popup_menu(self, e):
        self.autostart_var.set(self.is_autostart())
        self.menu.tk_popup(e.x_root, e.y_root)

    def _on_row_click(self, idx):
        row = self.rows[idx]
        hwnd = row.get("hwnd", 0)
        sid = row.get("sid")
        title = ""
        if sid:
            with self.lock:
                s = self.sessions.get(sid)
                if s:
                    title = s.get("title", "")
        if hwnd:
            switch_to_chat(hwnd, title)

    def _reset_row_timer(self, idx):
        sid = self.rows[idx].get("sid")
        if not sid:
            return
        with self.lock:
            s = self.sessions.get(sid)
            if s:
                now = time.time()
                s["state"] = "running"
                s["start_ts"] = now
                s["frozen_elapsed"] = 0
                s["updated_at"] = now

    def _clear_finished(self):
        with self.lock:
            self.sessions = {
                k: v for k, v in self.sessions.items()
                if v["state"] in ("running", "auth")
            }
            if not self.sessions:
                now = time.time()
                self.sessions["default"] = {
                    "id": "default", "hwnd": 0, "title": "等待刷新 Gemini 对话...", "platform": "Gemini",
                    "state": "success", "msg": "已清空", "start_ts": now,
                    "frozen_elapsed": 0, "updated_at": now, "active": True, "order": 99
                }

    def _apply_transition(self, s, raw_state, msg=None):
        st = ALIAS.get(str(raw_state).strip().lower(), "running")
        now = time.time()
        old_st = s["state"]
        if st == "running" and old_st != "running":
            s["start_ts"] = now
            s["frozen_elapsed"] = 0
            s["_warned"] = False
        elif old_st in ("running", "auth") and st in ("success", "failed"):
            s["frozen_elapsed"] = int(now - s["start_ts"])
            s["_warned"] = False
        if st != old_st:
            s["updated_at"] = now
        s["state"] = st
        if msg is not None:
            s["msg"] = str(msg)[:36]

    def upsert_session(self, sid, title, platform, raw_state, msg=None, hwnd=0, active=False, order=50):
        with self.lock:
            if "default" in self.sessions and sid != "default":
                del self.sessions["default"]
            now = time.time()
            if sid not in self.sessions:
                self.sessions[sid] = {
                    "id": sid,
                    "hwnd": hwnd,
                    "title": title or "未命名对话",
                    "platform": platform or "Gemini",
                    "state": "success",
                    "msg": msg or "",
                    "start_ts": now,
                    "frozen_elapsed": 0,
                    "updated_at": now,
                    "active": active,
                    "order": order,
                }
            s = self.sessions[sid]
            if hwnd:
                s["hwnd"] = hwnd
            if title:
                s["title"] = title
            if platform:
                s["platform"] = platform
            s["active"] = active
            s["order"] = order
            self._apply_transition(s, raw_state, msg)

    def _start_uia_watcher(self):
        ps_file = os.path.join(tempfile.gettempdir(), "gemini_sidecar_uia_watch.ps1")
        with open(ps_file, "w", encoding="utf-8-sig") as f:
            f.write(PS_WATCHER)

        def loop():
            while True:
                try:
                    proc = subprocess.Popen(
                        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_file, "-ParentPid", str(os.getpid())],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        text=True,
                        encoding="utf-8",
                        errors="ignore",
                        creationflags=CREATE_NO_WINDOW,
                    )
                    for line in proc.stdout:
                        line = line.strip()
                        if not line or not self.auto_watch:
                            continue
                        try:
                            data = json.loads(line)
                            raw_list = data.get("sessions") or []
                            if isinstance(raw_list, dict):
                                raw_list = [raw_list]
                            for item in raw_list:
                                sid = item.get("id")
                                if not sid:
                                    continue
                                self.upsert_session(
                                    sid=sid,
                                    title=item.get("title", "对话"),
                                    platform=item.get("platform", "Gemini"),
                                    raw_state=item.get("state", "success"),
                                    msg=item.get("msg", ""),
                                    hwnd=int(item.get("hwnd", 0)),
                                    active=bool(item.get("active", False)),
                                    order=int(item.get("order", 50)),
                                )
                        except Exception:
                            pass
                except Exception:
                    pass
                time.sleep(2)

        threading.Thread(target=loop, daemon=True).start()

    def _poll_files(self):
        for path in (STATUS_JSON, STATUS_TXT):
            try:
                if not os.path.exists(path):
                    continue
                mt = os.path.getmtime(path)
                if mt <= self.boot_ts:
                    continue
                if mt != self.mtimes.get(path):
                    self.mtimes[path] = mt
                    with open(path, "r", encoding="utf-8-sig") as f:
                        raw = f.read().strip()
                    if not raw:
                        continue
                    if raw.startswith("{"):
                        d = json.loads(raw)
                        name = d.get("name") or d.get("title") or "本地任务"
                        self.upsert_session(name, name, "Gemini", d.get("state", "running"), d.get("msg", ""), order=0)
                    else:
                        parts = raw.split("|", 1)
                        self.upsert_session("本地任务", "本地任务", "Gemini", parts[0], parts[1] if len(parts) > 1 else "", order=0)
            except Exception:
                pass

    def _start_http(self):
        hud = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                p = urlparse(self.path)
                if p.path == "/status":
                    qs = parse_qs(p.query)
                    st = qs.get("state", ["running"])[0]
                    msg = qs.get("msg", [None])[0]
                    name = qs.get("name", [None])[0] or qs.get("title", [None])[0] or "外部任务"
                    plat = qs.get("platform", ["Gemini"])[0]
                    hud.upsert_session(name, name, plat, st, msg, order=0)
                    self.send_response(200)
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(b"OK")
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, *args):
                return

        def serve():
            try:
                server = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), Handler)
                server.allow_reuse_address = True
                server.serve_forever()
            except Exception:
                pass

        threading.Thread(target=serve, daemon=True).start()

    def _check_hot_reload(self):
        try:
            mt = os.path.getmtime(SCRIPT_PATH)
            if mt != self.script_mtime:
                self.script_mtime = mt
                subprocess.Popen([sys.executable, SCRIPT_PATH], close_fds=True)
                self.root.destroy()
                return True
        except Exception:
            pass
        return False

    def _tick(self):
        if self._check_hot_reload():
            return
        self._poll_files()
        self.blink = not self.blink
        now = time.time()

        with self.lock:
            items = list(self.sessions.values())
            items.sort(
                key=lambda s: (
                    0 if s["state"] in ("running", "auth") else 1,
                    s.get("order", 50),
                    -s.get("updated_at", 0),
                )
            )
            top10 = [dict(x) for x in items[:MAX_ROWS]]

        count = max(1, len(top10))
        target_h = self.hdr_h + count * self.row_h + self.pad_b
        if target_h != self.cur_h:
            self.cur_h = target_h
            self.root.geometry(f"{self.w}x{target_h}+{self.root.winfo_x()}+{self.root.winfo_y()}")

        active_cnt = sum(1 for x in top10 if x["state"] in ("running", "auth"))
        if active_cnt > 0:
            self.hdr_var.set(f"📡 Gemini 最近对话 ({len(top10)}/10 · {active_cnt} 进行中)")
            self.frame.configure(highlightbackground="#38BDF8")
        else:
            self.hdr_var.set(f"📡 Gemini 最近对话 ({len(top10)}/10)")
            self.frame.configure(highlightbackground="#334155")

        for i in range(MAX_ROWS):
            row = self.rows[i]
            if i < len(top10):
                item = top10[i]
                st = item["state"]
                meta = STATES.get(st, STATES["running"])
                elapsed = int(now - item["start_ts"]) if meta["timed"] else item["frozen_elapsed"]
                # Runaway loop protection: warn & beep if a task runs continuously past warn_min
                warn_sec = self.warn_min * 60
                if st == "running" and warn_sec > 0 and elapsed >= warn_sec:
                    st = "warn"
                    meta = STATES["warn"]
                    if not item.get("_warned"):
                        with self.lock:
                            orig = self.sessions.get(item["id"])
                            if orig and not orig.get("_warned"):
                                orig["_warned"] = True
                                try:
                                    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                                except Exception:
                                    pass
                t_str = format_duration(elapsed)

                rbg = meta["row_bg"]
                fg = meta["color"]
                row["frame"].configure(bg=rbg)
                row["canvas"].configure(bg=rbg)
                row["idx_lbl"].configure(bg=rbg, text=f"{i+1}.")

                dot_color = fg if (not meta["timed"] or self.blink) else rbg
                row["canvas"].itemconfig(row["oval"], fill=dot_color)

                raw_t = item["title"]
                disp_title = raw_t[:18] + ("…" if len(raw_t) > 18 else "")
                row["title_lbl"].configure(bg=rbg, text=disp_title, fg=("#FFFFFF" if item.get("active") else "#CBD5E1"))

                badge = f"{meta['label']} {t_str}" if (meta["timed"] or elapsed > 0) else meta["label"]
                row["status_lbl"].configure(bg=rbg, text=badge, fg=fg)

                row["sid"] = item["id"]
                row["hwnd"] = item.get("hwnd", 0)
                row["frame"].place(x=2, y=self.hdr_h + i * self.row_h, width=self.w - 6, height=self.row_h - 2)
            else:
                row["sid"] = None
                row["hwnd"] = 0
                row["frame"].place_forget()

        self.root.after(400, self._tick)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    TaskHUD().run()
