@echo off
setlocal
chcp 65001 >nul

set "REPO_ROOT=%~dp0.."
if "%SIDECAR_PORT%"=="" set "SIDECAR_PORT=3006"
if "%SIDECAR_CONFIG%"=="" set "SIDECAR_CONFIG=%REPO_ROOT%\mcp-config.json"
if "%SIDECAR_LOG%"=="" set "SIDECAR_LOG=%REPO_ROOT%\proxy-live.log"

if not exist "%SIDECAR_CONFIG%" (
  echo [ERROR] mcp-config.json not found at "%SIDECAR_CONFIG%".
  echo Please run install.ps1 first or copy templates\mcp-config.example.json to mcp-config.json.
  pause
  exit /b 1
)

where mcp-superassistant-proxy >nul 2>&1
if not errorlevel 1 (
  mcp-superassistant-proxy --config "%SIDECAR_CONFIG%" --host 127.0.0.1 --port %SIDECAR_PORT% --outputTransport streamableHttp > "%SIDECAR_LOG%" 2>&1
) else (
  npx -y @srbhptl39/mcp-superassistant-proxy --config "%SIDECAR_CONFIG%" --host 127.0.0.1 --port %SIDECAR_PORT% --outputTransport streamableHttp > "%SIDECAR_LOG%" 2>&1
)
