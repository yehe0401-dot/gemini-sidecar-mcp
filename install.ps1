<#
.SYNOPSIS
    1-Click Windows installer for gemini-sidecar-mcp.
    Fetches official MCP packages via npm/uvx (no third-party binaries bundled),
    creates a sandboxed output directory, generates mcp-config.json, and creates a Desktop shortcut.
#>
param(
    [string]$OutputDir = (Join-Path ([Environment]::GetFolderPath("Desktop")) "gemini-output"),
    [switch]$SkipBlender,
    [switch]$NoShortcut
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  gemini-sidecar-mcp - 1-Click Windows Installer" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 1. Verify prerequisites
function Test-Cmd([string]$name) {
    return $null -ne (Get-Command $name -ErrorAction SilentlyContinue)
}

if (-not (Test-Cmd "node") -or -not (Test-Cmd "npm")) {
    Write-Host "[ERROR] Node.js (v18+) and npm are required. Install from https://nodejs.org/" -ForegroundColor Red
    exit 1
}

if (-not (Test-Cmd "python") -and -not (Test-Cmd "py")) {
    Write-Host "[WARN] Python 3.10+ not found in PATH. The floating 10-chat Task HUD requires Python (tkinter)." -ForegroundColor Yellow
}

# 2. Create sandboxed output directory
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
    Write-Host "[OK] Created sandboxed output folder: $OutputDir" -ForegroundColor Green
} else {
    Write-Host "[OK] Using existing sandboxed output folder: $OutputDir" -ForegroundColor Green
}

# 3. Install official MCP Proxy & MCP Servers via npm
Write-Host "`n[1/3] Installing official MCP SuperAssistant Proxy & MCP servers via npm..." -ForegroundColor Cyan
$npmPackages = @(
    "@srbhptl39/mcp-superassistant-proxy",
    "@modelcontextprotocol/server-filesystem",
    "context-mode",
    "@playwright/mcp"
)

foreach ($pkg in $npmPackages) {
    Write-Host "  -> npm install -g $pkg" -ForegroundColor Gray
    npm install -g $pkg
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[WARN] Global install of $pkg returned exit code $LASTEXITCODE; npx fallback will be used." -ForegroundColor Yellow
    }
}

# 4. Generate local mcp-config.json from template
Write-Host "`n[2/3] Generating parameterized mcp-config.json..." -ForegroundColor Cyan
$templatePath = Join-Path $RepoRoot "templates\mcp-config.example.json"
$configPath = Join-Path $RepoRoot "mcp-config.json"

$configObj = Get-Content -Path $templatePath -Raw -Encoding UTF8 | ConvertFrom-Json
$configObj.mcpServers.filesystem.args = @(
    "-y",
    "@modelcontextprotocol/server-filesystem",
    $OutputDir
)

$visionScript = Join-Path $RepoRoot "scripts\screen_vision_mcp.py"
$hasVisionDeps = $false
if (Test-Cmd "python") {
    python -c "import PIL, mcp" 2>$null
    if ($LASTEXITCODE -eq 0) { $hasVisionDeps = $true }
}
if ($hasVisionDeps) {
    $configObj.mcpServers."screen-vision".args = @($visionScript)
} else {
    Write-Host "  -> Python 'pillow' or 'mcp' not installed; omitting optional 'screen-vision' MCP server." -ForegroundColor Yellow
    Write-Host "     (Run 'pip install pillow mcp' later to enable read-only see_screen.)" -ForegroundColor DarkGray
    $configObj.mcpServers.PSObject.Properties.Remove("screen-vision")
}

if ($SkipBlender -or -not (Test-Cmd "uvx")) {
    if (-not $SkipBlender) {
        Write-Host "  -> 'uvx' not found; omitting optional 'blender' MCP server from mcp-config.json." -ForegroundColor Yellow
        Write-Host "     (Install uv from https://docs.astral.sh/uv/ later to enable BlenderMCP.)" -ForegroundColor DarkGray
    }
    $configObj.mcpServers.PSObject.Properties.Remove("blender")
}

$configJson = $configObj | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText($configPath, $configJson, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "[OK] Wrote local config: $configPath" -ForegroundColor Green

# 5. Create Desktop shortcut for 1-click launch
if (-not $NoShortcut) {
    Write-Host "`n[3/3] Creating Desktop shortcut..." -ForegroundColor Cyan
    $desktop = [Environment]::GetFolderPath("Desktop")
    $shortcutPath = Join-Path $desktop "Gemini Sidecar Workbench.lnk"
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($shortcutPath)
    $sc.TargetPath = Join-Path $RepoRoot "launch-workbench.bat"
    $sc.WorkingDirectory = $RepoRoot
    $sc.Description = "Launch Gemini Sidecar MCP Workbench (Multi-Monitor + 10-Chat HUD)"
    $sc.Save()
    Write-Host "[OK] Shortcut created: $shortcutPath" -ForegroundColor Green
}

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  Installation Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Next steps:"
Write-Host "  1. Install the Chrome extension 'MCP SuperAssistant' from Chrome Web Store / official GitHub Releases."
Write-Host "  2. In the extension settings, set MCP Proxy URL to: http://127.0.0.1:3006/mcp (StreamableHTTP) and set auto-execute delay to 3s."
Write-Host "  3. Copy templates\gemini-saved-info.md into Gemini -> Settings -> Saved Info (includes anti-loop guardrail)."
Write-Host "  4. Double-click 'Gemini Sidecar Workbench' on your Desktop (or run .\launch-workbench.bat)!"
