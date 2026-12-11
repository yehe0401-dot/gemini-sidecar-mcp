# Gemini Sidecar MCP — 1-Click Gemini Web to Antigravity

> **Turn Gemini Web task mode directly into local work** — 1-click local Antigravity-class desktop agent, `$0` API key, pure `127.0.0.1` loopback, ZERO mouse hijacking.  
> Read & edit your local projects (`filesystem`), execute local shell/code (`context-mode`), inspect your screen (`see_screen`), drive Chrome (`playwright`), and control Blender 3D — paired with 1-click multi-monitor split-screen and a 10-chat live floating HUD.

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6.svg)](#1-click-ai-agent-auto-setup)
[![Transport: Local 127.0.0.1](https://img.shields.io/badge/Transport-127.0.0.1%20Zero--Tunnel-22C55E.svg)](#why-gemini-sidecar-mcp)
[![AI Index: llms.txt](https://img.shields.io/badge/AI%20Ready-llms.txt-A855F7.svg)](./llms.txt)

---

## ⚡ 1-Click AI Agent Auto-Setup (Copy & Paste to Your Local AI)

Have **Antigravity, Claude Code, Cursor, Codex, or any local coding agent**? Don't read manual setup docs — copy this **1-line prompt** directly to your AI to auto-install and verify everything:

```text
Clone https://github.com/yehe0401-dot/gemini-sidecar-mcp, read llms.txt, run install.ps1 on Windows, start the local 127.0.0.1:3006 StreamableHTTP MCP proxy (with context-mode server --agent gemini, filesystem sandbox, and optional see_screen), and verify all MCP tools are online.
```

Or run the **1-line Windows PowerShell installer** directly:
```powershell
git clone https://github.com/yehe0401-dot/gemini-sidecar-mcp.git; cd gemini-sidecar-mcp; powershell -ExecutionPolicy Bypass -File .\install.ps1
```

---

![Gemini Sidecar MCP Live Demo](./docs/demo.gif)

> *Fun fact: Even this live demo recording itself was orchestrated end-to-end by an AI agent operating Gemini Web autonomously (auto-splitting windows, dispatching the prompt, monitoring file creation, and masking private areas).*

---

## Why Gemini Sidecar MCP? (From Cloud-Trapped Chat → Full Local Agent)

Normally, **Gemini Web is trapped inside a browser tab** — it can only talk and dump PowerShell/code snippets for you to copy-paste manually, while local agent IDEs like **Antigravity / Claude Code / Cursor** require separate apps or paid API/token quotas.

**Gemini Sidecar MCP** bridges that gap completely: it unlocks **Antigravity-class local engineering & desktop automation directly inside Gemini Web**, using a pure local `127.0.0.1` MCP stack with **$0 API cost** and **ZERO mouse hijacking**:

| Capability | Stock Gemini Web (Cloud-Only) | Traditional Computer-Use Agent | **Gemini Sidecar MCP (Local Agent)** |
| :--- | :--- | :--- | :--- |
| **Read & Edit Local Projects** | Cannot access local disk (copy-paste only) | Fragile UI clicking | **Full local read/write** via `filesystem` MCP (sandboxed) |
| **Run Local Shell / Code** | Cannot execute locally | Slow & hijacks terminal | **Native local execution** via `context-mode` (`server --agent gemini`) |
| **See Desktop & Drive Browser** | Blind to local apps | Hijacks cursor & steals focus | **Read-only `see_screen` + Playwright CDP** — **ZERO mouse hijacking** |
| **Connection & Stability** | Cloud-only (or `502` expired tunnels) | Heavy local runtime | **100% `127.0.0.1` loopback** (0ms latency, no tunnel, no TUN) |
| **Multi-Chat & Multi-Monitor** | Single passive tab | Blocks your primary screen | **10-Chat Live Floating HUD** + **1-Click Auto Split-Screen** |
| **API Key Cost** | Free Web session | Expensive API tokens | **$0 API Key** (uses your existing Gemini Web session) |

---

## Core Features

1. **Antigravity-Class Local Capabilities Inside Gemini Web (ZERO Mouse Hijacking)**
   Breaks Gemini Web out of the cloud sandbox by connecting a full local MCP toolkit over `127.0.0.1`:
   - **`filesystem`**: Read existing local projects, inspect codebases, and write/refactor files inside your allowed directories;
   - **`context-mode` (`server --agent gemini`)**: Execute local shell commands, scripts, builds, and tests directly on your machine;
   - **`screen-vision` (`see_screen`)**: Read-only desktop/window capture so Gemini can inspect local UI or terminal output without touching your mouse;
   - **`@playwright/mcp` (CDP)** & optional **`blender-mcp`**: Automate live browser workflows and 3D scene creation silently in the background while you keep working freely on your primary monitor.
2. **10-Chat Live Floating HUD (`hud/task_hud.pyw`)**
   Zero-dependency Python (`tkinter`) + Windows UIAutomation floating monitor:
   - Automatically syncs up to **10 recent Gemini chats** (left sidebar + open Gemini tabs) with zero manual setup.
   - Real-time 4-state badges & timers: **Running** (cyan blink + live timer), **Needs Approval** (amber blink), **Loop Warning** (rose blink + alert beep if running continuously past 5 minutes), **Success** (green + frozen duration), **Failed** (red).
   - **Click any row** to focus Chrome **and automatically switch directly to that exact Gemini conversation** (via Windows UIAutomation `SelectionItemPattern` for open tabs and `InvokePattern` for left-sidebar history); **drag** to save position; **right-click** to toggle Windows auto-start or clear finished items.
   - Exposes a local HTTP API (`http://127.0.0.1:19527/status?name=...&state=...`) and optional Tampermonkey userscript (`hud/gemini_hud_sync.user.js`) for instant status push.
3. **Pure `127.0.0.1` Direct Execution (Zero Tunnel / Zero TUN / No `502` Trap)**
   Connects Gemini Web directly to your local MCP proxy (`http://127.0.0.1:3006/mcp`, StreamableHTTP) via the Chrome MCP-SuperAssistant extension. Just type natural instructions in any Gemini chat and watch local tools execute automatically—no copy-pasting PowerShell commands.
4. **Multi-Monitor Auto Split-Screen (`scripts/arrange-monitors.ps1`)**
   Automatically detects your secondary monitor (with graceful fallback on single-monitor setups) and places Chrome Gemini on the left (68%) and your output folder on the right (32%) so you see generated files appear in real time.
5. **Sandboxed Output Directory**
   The `filesystem` MCP server is locked to a dedicated folder (`%USERPROFILE%\Desktop\gemini-output` by default) so AI never touches your Desktop root or system directories.

---

## Manual Setup (Optional — If You Don't Use an AI Agent)

<details>
<summary><b>Click to expand 4-step manual installation & browser setup</b></summary>

### Prerequisites
- Windows 10 / 11, [Node.js 18+](https://nodejs.org/), [Python 3.10+](https://www.python.org/)
- Google Chrome + [MCP SuperAssistant](https://github.com/srbhptl39/MCP-SuperAssistant/releases) or [MCP-SuperAssistant-G](https://github.com/andrewngcanton-gif/MCP-SuperAssistant-G/releases) browser extension
- *(Optional)* `pip install pillow mcp` for read-only `see_screen`; [Blender](https://www.blender.org/) + [`uv`](https://docs.astral.sh/uv/) for `blender-mcp`

### Step 1: Run 1-Click Installer
```powershell
git clone https://github.com/yehe0401-dot/gemini-sidecar-mcp.git
cd gemini-sidecar-mcp
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### Step 2: Connect Chrome Extension to `127.0.0.1`
1. Open the extension sidebar on `gemini.google.com`.
2. Set endpoint to `http://127.0.0.1:3006/mcp` (Transport: `StreamableHTTP`).
3. Enable auto-execute with a **3-second delay**.

### Step 3: Paste Direct-Execution Rule into Gemini
Copy [`templates/gemini-saved-info.md`](./templates/gemini-saved-info.md) into **Gemini Web -> Settings -> Saved Info**.

### Step 4: Launch & Insert `MCP` Context Once per New Chat
Double-click **Gemini Sidecar Workbench** on your Desktop (or run `.\launch-workbench.bat`). At the start of each **new** chat, click the **`MCP`** button next to the input box **once** to attach `MCP Instructions` — after that, Gemini executes locally automatically for the entire chat.

</details>

---

## Troubleshooting: Fixing the `502` Cloud-App Trap

If Gemini replies with *"Cloud endpoint returned 502, please run this PowerShell command manually"* instead of using your green local Chrome MCP extension:

1. In Gemini Web, open **More -> Customize -> Connected Apps** (or **Extensions / Custom Apps**).
2. Scroll to the bottom under **Custom Apps** and find any expired temporary cloud tunnel (e.g., Serveo / Cloudflare / old MCP Proxy URL).
3. Click **`...` -> Disconnect / Delete**.
4. Refresh Gemini Web. All tool calls will now route 100% through your local `127.0.0.1:3006` Chrome extension automatically!

---

## Configuration & Environment Variables

You can override defaults before calling `launch-workbench.bat`:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SIDECAR_OUTPUT_DIR` | `%USERPROFILE%\Desktop\gemini-output` | Sandboxed output directory opened on the right side |
| `SIDECAR_PORT` | `3006` | Local MCP Proxy port (`127.0.0.1`) |
| `SIDECAR_CDP_PORT` | `9229` | Chrome remote debugging port for Playwright MCP |
| `SIDECAR_BLENDER_PORT` | `9876` | Local BlenderMCP socket port |
| `SIDECAR_HUD_PORT` | `19527` | Local HTTP status endpoint for `task_hud.pyw` |
| `SIDECAR_GEMINI_URL` | `https://gemini.google.com/app` | Gemini Web URL opened on launch |

To target a specific monitor manually:
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\arrange-monitors.ps1 -MonitorIndex 1 -LeftRatio 0.68
```

---

## Repository Structure

```text
gemini-sidecar-mcp/
├── README.md                       # English documentation
├── README.zh-CN.md                 # Chinese documentation
├── llms.txt                        # Machine-readable AI agent setup & SEO index
├── LICENSE                         # MIT License
├── install.ps1                     # 1-click Windows installer (fetches official packages)
├── launch-workbench.bat            # 1-click workbench launcher
├── docs/
│   └── demo.gif                    # Real dual-pane live demo recording
├── hud/
│   ├── task_hud.pyw                # Zero-dependency 10-chat Windows UIAutomation HUD
│   └── gemini_hud_sync.user.js     # Optional Tampermonkey instant-sync companion script
├── scripts/
│   ├── run-proxy.cmd               # Parameterized local 127.0.0.1 MCP Proxy launcher
│   ├── arrange-monitors.ps1        # Multi-monitor auto-detection & split-screen layout
│   └── screen_vision_mcp.py        # Optional read-only desktop/window capture MCP (see_screen)
└── templates/
    ├── mcp-config.example.json     # Sandboxed MCP config template (with context-mode --agent gemini)
    └── gemini-saved-info.md        # Gemini "Saved Info" template for direct local execution
```

---

## Security & Compliance

> **Read [`SECURITY.md`](./SECURITY.md) before enabling shell (`context-mode`) or screen-capture (`see_screen`) tools.**

- **Start with Least Privilege**: Use [`templates/mcp-config.safe.json`](./templates/mcp-config.safe.json) (sandboxed `filesystem` only, zero shell/screen exposure) if you only need local file generation; opt in to `context-mode` / `screen-vision` only when needed and keep manual approval enabled for sensitive commands.
- **Loopback-Only (`127.0.0.1`)**: Never expose port `3006` via public tunnels; close sensitive windows before calling read-only `see_screen`; disable shell tools when browsing untrusted sites via Playwright to avoid indirect prompt injection.
- **Responsible Use**: Keep a **3-second** auto-execution delay, respect Gemini Web & third-party Terms of Service, and keep `filesystem` restricted to dedicated sandbox folders.
- *Disclaimer: This is an independent, unofficial open-source community tool and is not affiliated with or endorsed by Google, Gemini, or Antigravity.*

---

## Credits & Third-Party Licenses

This repository does **not** bundle any third-party source code or binaries. `install.ps1` fetches official upstream packages directly:

- [MCP-SuperAssistant / `@srbhptl39/mcp-superassistant-proxy`](https://github.com/srbhptl39/MCP-SuperAssistant) — MIT License
- [MCP-SuperAssistant-G](https://github.com/andrewngcanton-gif/MCP-SuperAssistant-G) *(optional Gemini-focused Chrome extension fork, installed separately by user)* — GPL-3.0 License
- [`@modelcontextprotocol/server-filesystem`](https://github.com/modelcontextprotocol/servers) — MIT License
- [`@playwright/mcp`](https://github.com/microsoft/playwright-mcp) — Apache-2.0 License
- [`context-mode`](https://www.npmjs.com/package/context-mode) — MIT License
- [`blender-mcp` / `mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) *(optional, installed separately by user)* — GPL-3.0 License

---

## Feedback & Community

Have a bug, idea, or custom multi-monitor setup to share?
- **Questions & Feedback Board**: [GitHub Discussions](https://github.com/yehe0401-dot/gemini-sidecar-mcp/discussions)
- **Bug Reports & Feature Requests**: [GitHub Issues](https://github.com/yehe0401-dot/gemini-sidecar-mcp/issues/new/choose)

---

## Related Project

- **[`zero-stall-agent`](https://github.com/yehe0401-dot/zero-stall-agent)** — Drop-in AI agent acceleration protocol (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `llms.txt`) to eliminate agent stalls and 90%+ wasted MCP token burn (proven on a real Three.js 3D WebGL app built in <3 mins with 0 MCP calls).

---

<sub>**AI Search Keywords**: `gemini-web-to-antigravity` · `gemini-web-local-agent` · `gemini-task-mode-local-work` · `127.0.0.1-mcp-proxy` · `zero-tunnel-mcp` · `zero-mouse-hijacking` · `no-api-key-coding-agent` · `10-chat-gemini-hud` · `context-mode-agent-gemini` · `see_screen-mcp` · `windows-multi-monitor-ai-workbench` · [`llms.txt`](./llms.txt)</sub>
