<#
  DOWNLOADS RESCUE  //  Byte's Student Toolkit  //  CASE 02  //  UGAHacks 12
  Sorts the loose files in your Downloads folder into tidy subfolders.

  HOW TO RUN (from the repo folder):
    powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1 -Practice
        preview on the practice folder (changes nothing)
    ... -Practice -Apply     actually move the practice files
    ... -Practice -Undo      put them all back
    Leave off -Practice to work on your real Downloads folder.
    -Path "C:\some\folder"   sort any other folder instead

  SAFETY: preview by default, never deletes, never overwrites, every move can be undone.
#>
param(
    [switch]$Apply,
    [switch]$Undo,
    [switch]$Practice,
    [string]$Path
)

# ================= YOUR SETTINGS (edit me!) =================
$Downloads = Join-Path $HOME "Downloads"

# Folder name = list of file extensions that go in it. Add your own!
$Rules = [ordered]@{
    "Documents"    = @(".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".md", ".pages")
    "Slides"       = @(".ppt", ".pptx", ".key", ".odp")
    "Spreadsheets" = @(".xls", ".xlsx", ".csv", ".numbers", ".ods")
    "Images"       = @(".png", ".jpg", ".jpeg", ".gif", ".heic", ".webp", ".svg", ".bmp")
    "Code"         = @(".py", ".java", ".c", ".cpp", ".js", ".ts", ".html", ".css", ".ipynb", ".json", ".sh", ".ps1")
    "Archives"     = @(".zip", ".rar", ".7z", ".tar", ".gz")
    "Installers"   = @(".exe", ".msi", ".dmg", ".pkg")
    "Audio+Video"  = @(".mp3", ".m4a", ".wav", ".mp4", ".mov")
}
# =============================================================

$RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if ($Practice) { $Downloads = Join-Path $RepoRoot "practice\Downloads" }
if ($Path)     { $Downloads = $Path }
$UndoLog = Join-Path $Downloads ".byte_undo.tsv"

Write-Host ""
Write-Host " CASE 02 // UGAHACKS 12 " -BackgroundColor Yellow -ForegroundColor Black -NoNewline
Write-Host "  Downloads Rescue  ->  $Downloads"
Write-Host ""

if (-not (Test-Path -LiteralPath $Downloads)) {
    Write-Host "Can't find $Downloads (tip: run reset_practice.ps1 first)" -ForegroundColor Red
    exit 1
}

# ---------- UNDO: replay the log backwards ----------
if ($Undo) {
    if (-not (Test-Path -LiteralPath $UndoLog)) { Write-Host "Nothing to undo."; exit 0 }
    $lines = @(Get-Content -LiteralPath $UndoLog)
    [array]::Reverse($lines)
    $restored = 0
    foreach ($line in $lines) {
        $kind, $a, $b = $line -split "`t"
        if ($kind -eq "MOVE" -and (Test-Path -LiteralPath $b) -and -not (Test-Path -LiteralPath $a)) {
            Move-Item -LiteralPath $b -Destination $a
            $restored++
        }
        elseif ($kind -eq "DIR" -and (Test-Path -LiteralPath $a)) {
            if (-not (Get-ChildItem -LiteralPath $a -Force)) { Remove-Item -LiteralPath $a }
        }
    }
    Remove-Item -LiteralPath $UndoLog
    Write-Host " UNDONE " -BackgroundColor DarkGreen -ForegroundColor White -NoNewline
    Write-Host "  Put $restored files back where they were."
    exit 0
}

# ---------- STEP 1: TRIGGER ----------
# You ran the script. (Later: byte.py can schedule it for every Sunday.)

# ---------- STEP 2: INSPECT - what's lying around? ----------
$skip = @(".crdownload", ".part", ".tmp", ".partial")
$files = Get-ChildItem -LiteralPath $Downloads -File | Where-Object {
    -not $_.Name.StartsWith(".") -and $_.Name -ne "desktop.ini" -and ($skip -notcontains $_.Extension.ToLower())
}
Write-Host "Found $($files.Count) loose files."
Write-Host ""

# ---------- STEP 3: DECIDE - which folder does each file belong in? ----------
function Get-Folder($file) {
    if ($file.Name -like "Screenshot*" -or $file.Name -like "Screen Shot*") { return "Screenshots" }
    foreach ($folder in $Rules.Keys) {
        if ($Rules[$folder] -contains $file.Extension.ToLower()) { return $folder }
    }
    return "Other"
}

# ---------- STEP 4: ACT - move it (or just show the plan) ----------
if ($Apply) { Set-Content -LiteralPath $UndoLog -Value @() }
$counts = [ordered]@{}
$installers = @()
foreach ($file in $files) {
    $folder = Get-Folder $file
    $counts[$folder] = 1 + [int]$counts[$folder]
    if ($folder -eq "Installers") { $installers += $file.Name }

    if (-not $Apply) {
        Write-Host ("  [PLAN] {0,-44} -> {1}\" -f $file.Name, $folder)
        continue
    }
    $destDir = Join-Path $Downloads $folder
    if (-not (Test-Path -LiteralPath $destDir)) {
        New-Item -ItemType Directory -Path $destDir | Out-Null
        Add-Content -LiteralPath $UndoLog -Value "DIR`t$destDir"
    }
    # never overwrite: "notes.txt" -> "notes (1).txt" if needed
    $dest = Join-Path $destDir $file.Name
    $n = 1
    while (Test-Path -LiteralPath $dest) {
        $dest = Join-Path $destDir ("{0} ({1}){2}" -f $file.BaseName, $n, $file.Extension)
        $n++
    }
    Move-Item -LiteralPath $file.FullName -Destination $dest
    Add-Content -LiteralPath $UndoLog -Value "MOVE`t$($file.FullName)`t$dest"
    Write-Host ("  [MOVED] {0,-43} -> {1}\" -f $file.Name, $folder) -ForegroundColor Cyan
}

# ---------- STEP 5: VERIFY - report what happened ----------
Write-Host ""
foreach ($folder in $counts.Keys) { Write-Host ("  {0,-14} {1,4} files" -f $folder, $counts[$folder]) }
if ($installers.Count -gt 0) {
    Write-Host ""
    Write-Host "  Old installers are probably safe to delete (Byte never deletes anything):" -ForegroundColor Yellow
    $installers | ForEach-Object { Write-Host "    - $_" }
}
Write-Host ""
if ($Apply) {
    $left = @(Get-ChildItem -LiteralPath $Downloads -File | Where-Object { -not $_.Name.StartsWith(".") -and ($skip -notcontains $_.Extension.ToLower()) }).Count
    Write-Host " CASE CLOSED " -BackgroundColor DarkGreen -ForegroundColor White -NoNewline
    Write-Host "  Sorted $($files.Count) files. Loose files left: $left. Changed your mind? Run again with -Undo"
}
else {
    Write-Host " PREVIEW ONLY " -BackgroundColor DarkMagenta -ForegroundColor White -NoNewline
    Write-Host "  Nothing changed. Run again with -Apply to do it for real."
}
