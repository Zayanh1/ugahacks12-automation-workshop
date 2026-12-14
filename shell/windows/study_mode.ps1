<#
  STUDY MODE  //  Byte's Student Toolkit  //  CASE 01  //  UGAHacks 12
  Opens everything you need to study, then runs a focus timer (Pomodoro)
  that tells you out loud when to take a break.

  HOW TO RUN (from the repo folder):
    powershell -ExecutionPolicy Bypass -File shell\windows\study_mode.ps1
    ... -Demo              15-second rounds, for showing it off live
    ... -Rounds 2 -Focus 50 -Break 10
    ... -NoLinks           just the timer
  Stop any time with Ctrl+C.
#>
param(
    [int]$Rounds = 4,
    [double]$Focus = 25,   # minutes
    [double]$Break = 5,    # minutes
    [switch]$Demo,
    [switch]$NoLinks
)

# ================= YOUR SETTINGS (edit me!) =================
$StudyLinks = @(
    "https://uga.view.usg.edu",          # eLC
    "https://outlook.office.com/mail/",  # UGAMail
    "https://ugahacks.com"
    # add your own: Notion, a class Discord, a lo-fi playlist...
)
$Voice = $true   # set to $false for a silent library session
# =============================================================

if ($Demo) { $Rounds = 1; $Focus = 0.25; $Break = 0.1 }

function Say($text) {
    Write-Host "  Byte: $text" -ForegroundColor Yellow
    if ($Voice) {
        try {
            Add-Type -AssemblyName System.Speech
            $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
            $speaker.Speak($text)
            $speaker.Dispose()
        } catch { }
    }
}

function Notify($title, $text) {
    try {
        Add-Type -AssemblyName System.Windows.Forms
        Add-Type -AssemblyName System.Drawing
        $n = New-Object System.Windows.Forms.NotifyIcon
        $n.Icon = [System.Drawing.SystemIcons]::Information
        $n.BalloonTipTitle = $title
        $n.BalloonTipText = $text
        $n.Visible = $true
        $n.ShowBalloonTip(5000)
        Start-Sleep -Milliseconds 500
        $n.Dispose()
    } catch { }
}

function Countdown($label, $minutes) {
    $total = [int]($minutes * 60)
    for ($left = $total; $left -gt 0; $left--) {
        $done = [int](100 * ($total - $left) / $total)
        $clock = "{0:00}:{1:00} left" -f [math]::Floor($left / 60), ($left % 60)
        Write-Progress -Activity $label -Status $clock -PercentComplete $done
        Start-Sleep -Seconds 1
    }
    Write-Progress -Activity $label -Completed
}

Write-Host ""
Write-Host " CASE 01 // UGAHACKS 12 " -BackgroundColor Yellow -ForegroundColor Black -NoNewline
Write-Host "  Study Mode: $Rounds rounds of $Focus min focus / $Break min break"
Write-Host ""

# STEP 1: TRIGGER - you ran it (or byte.py scheduled it before your study block)
# STEP 2: INSPECT - your list of study links (top of this file)
# STEP 3: DECIDE  - open them all, then alternate focus and break
# STEP 4: ACT
if (-not $NoLinks) {
    foreach ($url in $StudyLinks) {
        Start-Process $url
        Write-Host "  [OPENED] $url" -ForegroundColor Cyan
    }
}
Say "Study mode on. Good luck, detective."

for ($round = 1; $round -le $Rounds; $round++) {
    Countdown "FOCUS  round $round of $Rounds" $Focus
    if ($round -lt $Rounds) {
        Notify "Byte says: break time" "Round $round done. Stand up, drink water."
        Say "Break time. Round $round of $Rounds is done."
        Countdown "BREAK" $Break
        Say "Back to work. Round $($round + 1) starts now."
    }
}

# STEP 5: VERIFY - tell you it's over
Notify "Byte says: case closed" "$Rounds focus rounds done."
Say "Study session complete. Case closed."
Write-Host ""
Write-Host " CASE CLOSED " -BackgroundColor DarkGreen -ForegroundColor White -NoNewline
Write-Host "  $Rounds focus rounds done."
