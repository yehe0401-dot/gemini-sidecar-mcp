param(
    [string]$OutputDir = (Join-Path ([Environment]::GetFolderPath("Desktop")) "gemini-output"),
    [int]$MonitorIndex = -1,
    [double]$LeftRatio = 0.68
)

$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class SidecarWinMove {
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int X, int Y, int nWidth, int nHeight, bool bRepaint);
}
"@

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
}

$screens = [System.Windows.Forms.Screen]::AllScreens
if ($MonitorIndex -ge 0 -and $MonitorIndex -lt $screens.Length) {
    $target = $screens[$MonitorIndex]
} else {
    # Automatically pick the first non-primary (secondary) monitor; fall back to primary on single-monitor setups
    $target = $screens | Where-Object { -not $_.Primary } | Select-Object -First 1
    if (-not $target) {
        $target = [System.Windows.Forms.Screen]::PrimaryScreen
    }
}

$wa = $target.WorkingArea
$leftWidth = [int][Math]::Floor($wa.Width * $LeftRatio)
$rightWidth = $wa.Width - $leftWidth

# Open sandboxed output folder in Windows Explorer
Start-Process explorer.exe $OutputDir
Start-Sleep -Milliseconds 1500

$folderName = Split-Path -Leaf $OutputDir
$encodedName = [System.Uri]::EscapeDataString($folderName)

# Position output folder on the right side of the target monitor
$shell = New-Object -ComObject Shell.Application
foreach ($w in $shell.Windows()) {
    try {
        if ($w.LocationName -eq $folderName -or $w.LocationURL -match [regex]::Escape($encodedName)) {
            [SidecarWinMove]::ShowWindow([IntPtr]$w.HWND, 9) | Out-Null
            [SidecarWinMove]::MoveWindow([IntPtr]$w.HWND, ($wa.X + $leftWidth), $wa.Y, $rightWidth, $wa.Height, $true) | Out-Null
        }
    } catch {}
}

# Position Chrome Gemini window on the left side of the target monitor
Get-Process chrome -ErrorAction SilentlyContinue |
    Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -match "Gemini|Chrome" } |
    Select-Object -First 1 |
    ForEach-Object {
        [SidecarWinMove]::ShowWindow($_.MainWindowHandle, 9) | Out-Null
        [SidecarWinMove]::MoveWindow($_.MainWindowHandle, $wa.X, $wa.Y, $leftWidth, $wa.Height, $true) | Out-Null
    }
