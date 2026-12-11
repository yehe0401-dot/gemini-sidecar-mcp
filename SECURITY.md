# Security Policy & Threat Model / 安全边界与威胁模型

Because **gemini-sidecar-mcp** bridges a web-hosted LLM (`gemini.google.com`) to local Windows MCP servers, understanding and enforcing strict security boundaries is essential.

---

## 1. Network & Transport Boundary (Loopback-Only)
- **Strict `127.0.0.1` Binding**: Both the local MCP proxy (`127.0.0.1:3006`) and the floating HUD HTTP status server (`127.0.0.1:19527`) bind exclusively to the local loopback interface. They are **not** exposed to your LAN or the public internet.
- **No Cloud Tunnels Required**: We explicitly advise against exposing your local MCP proxy via temporary public tunnels (Serveo, ngrok, Cloudflare Quick Tunnels), which introduce unauthorized remote access and `502` desync risks.
- **Zero Telemetry**: None of the scripts in this repository phone home or transmit usage telemetry.

---

## 2. Capability Isolation & Least-Privilege Profiles

Users should choose the minimal capability profile that fits their task:

| Profile | Config Template | Enabled Tools | Risk Level & Recommended Usage |
| :--- | :--- | :--- | :--- |
| **Safe Sandbox (Recommended for beginners)** | [`templates/mcp-config.safe.json`](./templates/mcp-config.safe.json) | `filesystem` (locked to `%USERPROFILE%\Desktop\gemini-output` only) | **Low** — No shell execution, no screen capture, no browser control. Ideal for generating webpages, docs, and isolated scripts. |
| **Full Local Agent (Opt-In Power Mode)** | [`templates/mcp-config.example.json`](./templates/mcp-config.example.json) | `filesystem` + `context-mode` (shell/code) + optional `screen-vision` (`see_screen`, read-only) + `playwright` + optional `blender` | **Elevated** — Grants local command execution and screen reading. Enable **only** on trusted prompts and keep manual approval enabled for destructive actions. |

### Per-Tool Security Boundaries
1. **`filesystem` MCP**:
   - Hard-restricted via allowlist arguments to a dedicated sandbox directory (`%USERPROFILE%\Desktop\gemini-output` by default).
   - **Never** add `C:\`, `%USERPROFILE%`, or `.ssh` / credential directories to the allowlist.
2. **`context-mode` (`server --agent gemini`) — Shell & Code Execution**:
   - Grants local shell/script execution capabilities.
   - **Required safeguard**: When working outside a disposable sandbox folder, keep **manual confirmation** enabled in the Chrome MCP extension so every command is reviewed before execution. Remove `context-mode` from `mcp-config.json` if you only need file generation.
3. **`screen-vision` (`see_screen`) — Strictly Read-Only & Opt-In**:
   - Disabled by default unless `pillow` and `mcp` are explicitly installed.
   - Strictly **read-only** image capture (zero mouse/keyboard injection).
   - **Privacy warning**: Close password managers, banking tabs, and private chats before invoking `see_screen`, as captured images are sent to your active Gemini Web session.
4. **`@playwright/mcp` (CDP `127.0.0.1:9229`)**:
   - Beware of **indirect prompt injection** when instructing Gemini to browse untrusted third-party websites while local shell/file tools are simultaneously enabled. Prefer disabling `context-mode` when browsing untrusted sites.

---

## 3. Anti-Loop & Human-in-the-Loop Guardrails
- **Auto-Execute Delay**: If you enable auto-execute in the Chrome extension for sandboxed tasks, keep a **3-second minimum delay** to respect platform rate limits and give yourself time to hit Stop.
- **2-Strike Soft Circuit Breaker**: [`templates/gemini-saved-info.md`](./templates/gemini-saved-info.md) instructs Gemini to stop immediately after 2 consecutive identical tool errors and pause after 10 autonomous calls.
- **HUD Timeout Red-Light Warning**: `hud/task_hud.pyw` includes a configurable timeout warning (`⏱ 5m Warn` by default) that flashes red and beeps if any conversation runs continuously past your threshold.

---

## 4. Reporting a Security Issue / 安全漏洞反馈
If you discover a security flaw in any script in this repository, please open an issue via [GitHub Issues](https://github.com/yehe0401-dot/gemini-sidecar-mcp/issues) or start a thread in [GitHub Discussions](https://github.com/yehe0401-dot/gemini-sidecar-mcp/discussions).

---

## 中文简要说明
1. **仅本机回环**：所有本地服务严格绑定 `127.0.0.1`，不暴露局域网或公网，不采集遥测。
2. **最小权限分级**：
   - 新手或仅做文件/网页生成，优先使用零 Shell 暴露的最小配置 [`templates/mcp-config.safe.json`](./templates/mcp-config.safe.json)（仅开放 `Desktop\gemini-output` 目录沙盒）；
   - 开启 `context-mode`（本地命令执行）或只读 `screen-vision`（`see_screen`）属于高权限模式：建议在浏览器扩展中对破坏性命令保持**手动确认**，调用看屏前遮蔽密码/隐私窗口，且浏览不受信任网页时关闭本地 Shell 工具以防间接提示词注入。
3. **防死循环双保险**：扩展保持 3 秒延时 + Saved Info 连续报错 2 次熔断 + 悬浮窗红光超时预警。
