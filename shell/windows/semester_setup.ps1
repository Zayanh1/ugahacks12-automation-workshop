<#
  SEMESTER SETUP  //  Byte's Student Toolkit  //  CASE 03  //  UGAHacks 12
  Makes a folder for every class, each with Lectures / Homework / Exams / Notes.

  HOW TO RUN (from the repo folder):
    powershell -ExecutionPolicy Bypass -File shell\windows\semester_setup.ps1
    ... -Classes CSCI-1302,MATH-2250       use these classes instead of the list below
    ... -Practice                          build it inside the practice folder
  Safe to run again: folders that already exist are left alone. Nothing is deleted.
#>
param(
    [string[]]$Classes,
    [string]$Semester,
    [switch]$Practice,
    [switch]$NoOpen
)

# ================= YOUR SETTINGS (edit me!) =================
$MyClasses   = @("CSCI-1302", "MATH-2250", "ENGL-1102")
$ClassesRoot = Join-Path $HOME "Classes"
$Subfolders  = @("Lectures", "Homework", "Exams", "Notes")
# =============================================================

$RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if ($Practice) { $ClassesRoot = Join-Path $RepoRoot "practice\Classes" }
# (-File passes "A,B" as one string, so split on commas ourselves)
if ($Classes)  { $MyClasses = @($Classes -join "," -split "," | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }

# Work out the semester from today's date: Jan-May Spring, Jun-Jul Summer, Aug-Dec Fall
if (-not $Semester) {
    $m = (Get-Date).Month
    $season = if ($m -le 5) { "Spring" } elseif ($m -le 7) { "Summer" } else { "Fall" }
    $Semester = "$season-$((Get-Date).Year)"
}
$SemesterDir = Join-Path $ClassesRoot $Semester

Write-Host ""
Write-Host " CASE 03 // UGAHACKS 12 " -BackgroundColor Yellow -ForegroundColor Black -NoNewline
Write-Host "  Semester Setup  ->  $SemesterDir"
Write-Host ""

# STEP 1: TRIGGER - run once at the start of each semester
# STEP 2: INSPECT - which class folders already exist?
# STEP 3: DECIDE  - every class needs every subfolder
# STEP 4: ACT     - create only what's missing
$made = 0; $existing = 0
foreach ($class in $MyClasses) {
    foreach ($sub in $Subfolders) {
        $dir = Join-Path (Join-Path $SemesterDir $class) $sub
        if (Test-Path -LiteralPath $dir) {
            $existing++
        } else {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            $made++
        }
    }
    Write-Host ("  [OK] {0}\  ({1})" -f $class, ($Subfolders -join ", ")) -ForegroundColor Cyan
}

# STEP 5: VERIFY
Write-Host ""
Write-Host " CASE CLOSED " -BackgroundColor DarkGreen -ForegroundColor White -NoNewline
Write-Host "  $made new folders, $existing already there."
if (-not $NoOpen) { Invoke-Item $SemesterDir }
