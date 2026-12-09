# Gemini "Saved Info" Template (Direct Local Execution via Chrome MCP-SuperAssistant)

Paste the block below into **Gemini Web -> Settings -> Saved Info** (or your Gem's custom instructions).
This ensures Gemini directly invokes your local `127.0.0.1` MCP tools via the Chrome extension instead of asking you to copy-paste shell commands.

---

## English Version

```markdown
When I ask you to create files, build apps/webpages, automate browser tasks, or generate 3D scenes locally:
1. Always invoke the connected local MCP tools directly through the Chrome MCP-SuperAssistant extension (using standard tool-call blocks). Do NOT fall back to asking me to manually copy-paste PowerShell or terminal commands unless a tool call genuinely fails after retrying.
2. All generated files MUST be written strictly inside my designated sandbox output folder (`gemini-output` on Desktop). Never write to system directories or outside the allowed workspace roots.
3. For multi-step tasks, execute tool calls cleanly step by step, verify the output files exist, and report a concise summary with the created file paths when finished.
4. Anti-Loop Guardrail: If the same tool call fails 2 times in a row, STOP immediately and explain the error to me instead of retrying endlessly. Never exceed 10 consecutive autonomous tool calls in a single turn without pausing to summarize progress and ask for confirmation.
```

---

## 中文版（直接粘贴到 Gemini「已保存的信息」）

```markdown
当我让你在本地创建文件、制作网页/小工具、操作浏览器或生成 3D 场景时：
1. 始终直接通过已连接的本机 Chrome MCP-SuperAssistant 扩展调用本地 MCP 工具执行，不要把 PowerShell / 终端命令甩给我让我手动复制粘贴执行（除非工具调用重试后仍真实报错）。
2. 所有产出文件必须严格写入指定的安全产出目录（桌面 `gemini-output` 文件夹），严禁写入系统目录或越权路径。
3. 多步骤任务请按步骤依次调用工具并验证产出文件已生成，完成后用简短清单汇报生成的文件名与路径。
4. 防死循环熔断规则：如果同一个工具调用连续失败 2 次，必须立刻停止并向我说明报错原因，严禁无限重试；单轮连续自动调用工具不得超过 10 次，超过时先汇报当前进度并暂停等待我确认。
```
