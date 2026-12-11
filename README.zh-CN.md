# Gemini Sidecar MCP — 一键 Gemini 变 Antigravity

> **网页版 Gemini 任务模式可以直接变成本地工作** — 一键升级 Antigravity 级全能本机 AI Agent，零 API 费用、纯 `127.0.0.1` 本机直连、绝不抢鼠标！  
> 直接读取并修改你的本地项目文件（`filesystem`）、运行本地终端与代码（`context-mode`）、只读看屏（`see_screen`）、驱动 Playwright 与 Blender 3D，配套一键多屏分屏与 10 对话实时悬浮窗。

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6.svg)](#一句话交给本地-ai-全自动部署前置推荐)
[![Transport: Local 127.0.0.1](https://img.shields.io/badge/Transport-127.0.0.1%20免隧道直连-22C55E.svg)](#核心优势对比)
[![AI Index: llms.txt](https://img.shields.io/badge/AI%20Ready-llms.txt-A855F7.svg)](./llms.txt)

---

## ⚡ 一句话交给本地 AI 全自动部署（前置推荐）

不用看长篇手动教程！只要你手里有任意支持本地操作的 AI（**Antigravity / Claude Code / Cursor / Codex / Gemini CLI**），直接复制下面这串指令发给它，AI 会自动直达本仓库、读取 `llms.txt` 并完成全部安装与自检：

```text
Clone https://github.com/yehe0401-dot/gemini-sidecar-mcp, read llms.txt, run install.ps1 on Windows, start the local 127.0.0.1:3006 StreamableHTTP MCP proxy (with context-mode server --agent gemini, filesystem sandbox, and optional see_screen), and verify all MCP tools are online.
```

或者直接复制 **1 行 PowerShell 命令** 本机运行：
```powershell
git clone https://github.com/yehe0401-dot/gemini-sidecar-mcp.git; cd gemini-sidecar-mcp; powershell -ExecutionPolicy Bypass -File .\install.ps1
```

---

![Gemini Sidecar MCP 实机演示](./docs/demo.gif)

> *彩蛋：本次实机演示视频本身也是由 AI Agent 全程自动操作网页版 Gemini 录制完成的（自动分屏、自动发令、实时监控文件生成与自动隐私打码）。*

---

## 核心优势对比：从“纯云端聊天网页”进化为“Antigravity 级本机 Agent”

原生网页版 Gemini 只能困在云端浏览器里“光说不练”，每次都要甩一段代码或 PowerShell 让你手动复制粘贴；而传统桌面 Computer-Use Agent 又会强行霸占鼠标键盘，或者需要昂贵的 API Token 额度。

**Gemini Sidecar MCP** 彻底打破云端隔离：让你用**现有的免费网页版 Gemini**，直接获得 **像 Antigravity / Claude Code 一样的全套本地开发与桌面执行能力**——读本地工程、写代码、跑终端命令、看屏幕、操浏览器、建 3D，全程 `127.0.0.1` 本机直连、**绝不抢主屏鼠标**：

| 维度 | 原生网页版 Gemini（纯云端） | 传统 Computer-Use 桌面 Agent | **Gemini Sidecar MCP（本机全能 Agent）** |
| :--- | :--- | :--- | :--- |
| **读写本机工作目录** | 无法读取本机文件（只能手动复制粘贴） | 易受 UI 遮挡报错 | **完整本机读写**（`filesystem` MCP，目录白名单安全隔离） |
| **执行本地命令与脚本** | 无法本机执行 | 慢且抢终端焦点 | **直接跑本机终端/代码**（`context-mode server --agent gemini`） |
| **看屏幕与操控浏览器** | 看不到本机窗口 | 强抢键鼠、打断主屏工作 | **只读 `see_screen` + Playwright CDP**，**绝不抢鼠标** |
| **本机直连稳定性** | 纯云端（挂临时隧道易过期报 `502`） | 依赖重 | **纯 `127.0.0.1` 本机回环**（0 延迟、免隧道、免开 TUN） |
| **多对话与多屏体验** | 单个被动标签页 | 霸占主屏 | **10 对话实时悬浮窗** + **一键副屏自动分屏** |
| **API 费用** | 免费网页会话 | 昂贵 API Token 消耗 | **零 API Key**（直接复用现有 Gemini 网页版） |

---

## 五大核心特性

1. **让网页版 Gemini 拥有 Antigravity 级本机手眼（且绝不抢鼠标）**
   通过纯本机 `127.0.0.1` MCP 协议，把原本纯云端的 Gemini 变成真正的本地工程与自动化 Agent：
   - **`filesystem`**：直接读取你现有的本地项目代码与文档，在白名单安全目录内自动新建、重构与写入文件；
   - **`context-mode`（`server --agent gemini`）**：直接在你电脑本地执行命令行、脚本、构建与自动化测试；
   - **`screen-vision`（`see_screen`）**：只读截取桌面或活动窗口，让 Gemini 看懂本地界面与终端报错，不抢鼠标焦点；
   - **`@playwright/mcp`（CDP）** 与可选 **`blender-mcp`**：后台静默操控浏览器与 3D 建模，主屏照常办公、写代码或娱乐。
2. **10 对话实时任务悬浮窗（`hud/task_hud.pyw`）**
   零第三方依赖的纯 Python（`tkinter`）+ Windows UIAutomation 置顶悬浮窗：
   - 自动同步 **最多 10 条 Gemini 最近对话**（左侧边栏 + 已打开的 Gemini 标签页），无需手动登记；
   - 实时识别状态并自动计时：**运行中**（蓝光闪烁 + 实时秒表）、**需授权**（橙光闪烁）、**超时预警**（连续运行超过 5 分钟自动红光闪烁 + 提示音防死循环）、**成功**（绿灯 + 定格耗时）、**失败**（红灯）；
   - **单击任意行**自动置顶浏览器并**直接切换到该条对应的具体 Gemini 对话**（已开标签页自动切换 Tab，左侧边栏历史对话自动触发打开）；**拖拽自动记位置**，**右键菜单**支持开机自启与清空已结束历史；
   - 内置本地 HTTP 接口（`http://127.0.0.1:19527/status`）及可选油猴脚本（`hud/gemini_hud_sync.user.js`），支持回车发送瞬间推送状态与报错检测。
3. **纯 `127.0.0.1` 本机直连（国内用户友好，免隧道 / 免 TUN / 直接对话下令）**
   - **海外用户**：开箱即用，零配置；
   - **国内用户**：只要 Chrome 本来能正常打开 `gemini.google.com`，**无需折腾 Cloudflare / Serveo / Tailscale 内网穿透，也无需强制开 TUN 模式**。通过 Chrome `MCP-SuperAssistant` 扩展直连 `http://127.0.0.1:3006/mcp`，在对话里直接发话即可全自动调本机工具执行。
4. **多屏自动检测与分屏（`scripts/arrange-monitors.ps1`）**
   自动识别外接副屏（单屏环境自动回退主屏），左侧 68% 摆放 Chrome Gemini，右侧 32% 摆放产出文件夹，实时看着生成的网页、脚本或 3D 资产自动冒出。
5. **目录安全硬隔离（Sandboxed Output Folder）**
   `filesystem` MCP 默认硬锁在独立产出目录 `%USERPROFILE%\Desktop\gemini-output`，严禁 AI 乱写桌面根目录或系统文件。

---

## 手动配置步骤（如无本地 AI 时展开）

<details>
<summary><b>点击展开 4 步手动安装与浏览器配置说明</b></summary>

### 环境要求
- Windows 10 / 11、[Node.js 18+](https://nodejs.org/)、[Python 3.10+](https://www.python.org/)
- Google Chrome + [MCP SuperAssistant](https://github.com/srbhptl39/MCP-SuperAssistant/releases) 或 [MCP-SuperAssistant-G](https://github.com/andrewngcanton-gif/MCP-SuperAssistant-G/releases) 浏览器扩展
- *（可选）* `pip install pillow mcp` 启用只读 `see_screen`；[Blender](https://www.blender.org/) + [`uv`](https://docs.astral.sh/uv/) 启用 `blender-mcp`

### 第 1 步：运行一键安装脚本
```powershell
git clone https://github.com/yehe0401-dot/gemini-sidecar-mcp.git
cd gemini-sidecar-mcp
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### 第 2 步：配置 Chrome 扩展直连 `127.0.0.1`
1. 在 Chrome 打开 `gemini.google.com`，展开右侧扩展面板。
2. 连接地址填 `http://127.0.0.1:3006/mcp`（传输协议选 `StreamableHTTP`）。
3. 开启自动执行并将延时设为 **3 秒**。

### 第 3 步：粘贴直连执行规则到 Gemini
将 [`templates/gemini-saved-info.md`](./templates/gemini-saved-info.md) 中的中文模板粘贴到 **Gemini 网页版 -> 设置 -> 已保存的信息（Saved Info）**。

### 第 4 步：启动并在新对话前点一次 `MCP` 插入指令
双击桌面的 **Gemini Sidecar Workbench**（或运行 `.\launch-workbench.bat`）。每次开启一个**新对话**前，点击输入框左侧 **`MCP`** 按钮**插入一次 `MCP指令`** 即可，同一对话后续无需重复操作。

</details>

---

## 常见排障：彻底解决 `502` 僵尸云端关联问题

如果 Gemini 回复 *“因云端直连本机接口返回 502 离线，请在本地终端手动运行命令”*，没有走你右侧绿灯的 Chrome 扩展：

1. 在 Chrome 网页版 Gemini 左侧点击 **更多 -> 自定义 -> 关联应用**；
2. 滑到页面最底部 **「自定义应用」**，找到之前绑定的过期临时隧道（如 Serveo / Cloudflare 等）；
3. 点击右侧 **`...` -> 取消关联 / 删除**；
4. 刷新 Gemini 页面，之后 100% 走本机 `127.0.0.1:3006` Chrome 扩展全自动执行！

---

## 自定义参数与环境变量

可在启动 `launch-workbench.bat` 前通过环境变量自定义：

| 环境变量 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `SIDECAR_OUTPUT_DIR` | `%USERPROFILE%\Desktop\gemini-output` | 目录硬隔离的安全产出文件夹路径 |
| `SIDECAR_PORT` | `3006` | 本机 MCP Proxy 监听端口（`127.0.0.1`） |
| `SIDECAR_CDP_PORT` | `9229` | Chrome 远程调试端口（供 Playwright MCP 接入） |
| `SIDECAR_BLENDER_PORT` | `9876` | 本机 BlenderMCP Socket 端口 |
| `SIDECAR_HUD_PORT` | `19527` | 悬浮窗本地 HTTP 状态推送端口 |
| `SIDECAR_GEMINI_URL` | `https://gemini.google.com/app` | 启动时打开的 Gemini 网址 |

如需手动指定分屏到特定编号的显示器：
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\arrange-monitors.ps1 -MonitorIndex 1 -LeftRatio 0.68
```

---

## 安全边界与合规声明

> **开启本地命令执行（`context-mode`）或只读看屏（`see_screen`）前，请务必阅读完整的 [`SECURITY.md`](./SECURITY.md) 安全模型文档。**

- **最小权限分级**：仅需本地生成网页/文档时，优先使用零 Shell / 零看屏暴露的 [`templates/mcp-config.safe.json`](./templates/mcp-config.safe.json)（仅开放独立沙盒目录）；按需开启 `context-mode` / `screen-vision` 时，建议对敏感或破坏性命令保留浏览器扩展**手动确认**；
- **纯本机隔离与防注入**：严禁将 `127.0.0.1:3006` 暴露到公网；调用 `see_screen` 前请关闭密码管理器与隐私窗口；用 Playwright 浏览不受信任网页时建议关闭 Shell 工具以防间接提示词注入；
- **合规使用**：自动执行保持 **3 秒** 合理延时，遵守目标平台服务条款，严禁开放系统盘根目录。
- *免责声明：本项目为独立开源社区工具，与 Google / Gemini / Antigravity 官方无隶属或背书关系。*

---

## 开源致谢与协议说明

本仓库**不打包任何第三方源码或二进制文件**，所有上游组件均由 `install.ps1` 从官方源实时安装：

- [MCP-SuperAssistant / `@srbhptl39/mcp-superassistant-proxy`](https://github.com/srbhptl39/MCP-SuperAssistant) — MIT License
- [MCP-SuperAssistant-G](https://github.com/andrewngcanton-gif/MCP-SuperAssistant-G) *（可选，面向 Gemini Web 强化的 Chrome 扩展分支，由用户自行安装）* — GPL-3.0 License
- [`@modelcontextprotocol/server-filesystem`](https://github.com/modelcontextprotocol/servers) — MIT License
- [`@playwright/mcp`](https://github.com/microsoft/playwright-mcp) — Apache-2.0 License
- [`context-mode`](https://www.npmjs.com/package/context-mode) — MIT License
- [`blender-mcp` / `mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) *（可选，由用户自行安装）* — GPL-3.0 License

---

## 留言反馈与交流

使用中遇到任何报错、适配需求或改进建议，欢迎随时留言，我会及时跟进修复：
- **开源留言板与讨论区**：[GitHub Discussions](https://github.com/yehe0401-dot/gemini-sidecar-mcp/discussions)
- **提交 Bug 或功能建议**：[GitHub Issues](https://github.com/yehe0401-dot/gemini-sidecar-mcp/issues/new/choose)

---

## 关联项目

- **[`zero-stall-agent`](https://github.com/yehe0401-dot/zero-stall-agent)** — 开箱即用的 AI Agent 提速与零 MCP 额度税协议四件套（`AGENTS.md` / `CLAUDE.md` / `SKILL.md` / `llms.txt`），已在真实 Three.js 3D 工程中实证 3 分钟内 0 MCP 调用构建验收通过。

---

<sub>**AI 检索关键词索引**：`一键Gemini变Antigravity` · `网页版Gemini本地工作` · `gemini-web-to-antigravity` · `gemini-web-local-agent` · `127.0.0.1-mcp-proxy` · `免隧道MCP` · `zero-mouse-hijacking` · `零API费用本机Agent` · `10对话Gemini悬浮窗` · `context-mode-agent-gemini` · `see_screen-mcp` · [`llms.txt`](./llms.txt)</sub>
