@echo off
setlocal
chcp 65001 >nul
title Gemini Sidecar MCP - Launching Workbench

set "REPO_ROOT=%~dp0"
if "%SIDECAR_OUTPUT_DIR%"=="" set "SIDECAR_OUTPUT_DIR=%USERPROFILE%\Desktop\gemini-output"
if "%SIDECAR_PORT%"=="" set "SIDECAR_PORT=3006"
if "%SIDECAR_CDP_PORT%"=="" set "SIDECAR_CDP_PORT=9229"
if "%SIDECAR_BLENDER_PORT%"=="" set "SIDECAR_BLENDER_PORT=9876"
if "%SIDECAR_GEMINI_URL%"=="" set "SIDECAR_GEMINI_URL=https://gemini.google.com/app"

if not exist "%SIDECAR_OUTPUT_DIR%" mkdir "%SIDECAR_OUTPUT_DIR%"

echo ============================================================
echo   Gemini Sidecar MCP - Hands-Free Local AI Workbench
echo   Output Sandbox : %SIDECAR_OUTPUT_DIR%
echo   MCP Proxy      : http://127.0.0.1:%SIDECAR_PORT%/mcp
echo   HUD API        : http://127.0.0.1:19527/status
echo ============================================================

:: 1. Optional: Start Blender + BlenderMCP silently in background if installed
netstat -ano | findstr ":%SIDECAR_BLENDER_PORT% " | findstr "LISTENING" >nul
if errorlevel 1 (
  set "BLENDER_EXE="
  if defined SIDECAR_BLENDER_EXE if exist "%SIDECAR_BLENDER_EXE%" set "BLENDER_EXE=%SIDECAR_BLENDER_EXE%"
  if not defined BLENDER_EXE (
    for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do (
      if exist "%%D\blender.exe" set "BLENDER_EXE=%%D\blender.exe"
    )
  )
  if defined BLENDER_EXE (
    echo [1/5] Starting BlenderMCP in background: "%BLENDER_EXE%"
    start "Blender-MCP" /min "%BLENDER_EXE%" --python-expr "import bpy; bpy.ops.blendermcp.start_server() if hasattr(bpy.ops, 'blendermcp') else print('BlenderMCP addon not enabled')"
    timeout /t 4 /nobreak >nul
  ) else (
    echo [1/5] Blender not detected, skipping BlenderMCP (optional).
  )
) else (
  echo [1/5] BlenderMCP already listening on :%SIDECAR_BLENDER_PORT%.
)

:: 2. Start local MCP Proxy on 127.0.0.1 (zero cloud tunnel, zero TUN required)
netstat -ano | findstr ":%SIDECAR_PORT% " | findstr "LISTENING" >nul
if errorlevel 1 (
  echo [2/5] Starting local MCP Proxy on 127.0.0.1:%SIDECAR_PORT%...
  start "Gemini-Sidecar-MCP-Proxy" /min cmd /c ""%REPO_ROOT%scripts\run-proxy.cmd""
  timeout /t 4 /nobreak >nul
) else (
  echo [2/5] Local MCP Proxy already listening on :%SIDECAR_PORT%.
)

:: 3. Launch 10-Conversation Live Task HUD (no console window)
echo [3/5] Launching Gemini 10-Chat Live Task HUD...
where pythonw >nul 2>&1
if not errorlevel 1 (
  start "" pythonw "%REPO_ROOT%hud\task_hud.pyw"
) else (
  where pyw >nul 2>&1
  if not errorlevel 1 (
    start "" pyw "%REPO_ROOT%hud\task_hud.pyw"
  ) else (
    echo [WARN] pythonw/pyw not found in PATH. Install Python 3.10+ to enable the floating HUD.
  )
)

:: 4. Open Gemini Web in Chrome with local CDP port for Playwright MCP
echo [4/5] Opening Gemini Web in Chrome (CDP :%SIDECAR_CDP_PORT%)...
start "" chrome.exe --remote-debugging-port=%SIDECAR_CDP_PORT% "%SIDECAR_GEMINI_URL%"
timeout /t 2 /nobreak >nul

:: 5. Auto-detect secondary monitor and arrange split-screen (Gemini left + Output folder right)
echo [5/5] Arranging multi-monitor split-screen layout...
powershell -NoProfile -ExecutionPolicy Bypass -File "%REPO_ROOT%scripts\arrange-monitors.ps1" -OutputDir "%SIDECAR_OUTPUT_DIR%"

exit /b 0
