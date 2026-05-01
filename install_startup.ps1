$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$startupFolder = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup"
$sourceBat = Join-Path $projectRoot "start_airtouch.bat"
$targetBat = Join-Path $startupFolder "start_airtouch.bat"

Copy-Item -LiteralPath $sourceBat -Destination $targetBat -Force
Write-Host "AirTouch will now auto-launch when you sign in."
Write-Host "Copied to: $targetBat"
