<#
  Rebuild the practice Downloads folder so you can try the tools again.
  Only touches the repo's practice\ folder - never your real files.
    powershell -ExecutionPolicy Bypass -File shell\windows\reset_practice.ps1
  (python byte.py reset does the same thing, plus the Python tools' practice files)
#>
$RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$Practice = Join-Path $RepoRoot "practice"
$Target = Join-Path $Practice "Downloads"
if (Test-Path -LiteralPath $Target) { Remove-Item -LiteralPath $Target -Recurse -Force }
$Classes = Join-Path $Practice "Classes"
if (Test-Path -LiteralPath $Classes) { Remove-Item -LiteralPath $Classes -Recurse -Force }
New-Item -ItemType Directory -Path $Practice -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $RepoRoot "practice_seed\Downloads") -Destination $Target -Recurse
Write-Host "Practice Downloads folder is fresh: $Target" -ForegroundColor Green
