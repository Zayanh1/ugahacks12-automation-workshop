"""Desktop notifications on Windows, macOS and Linux, using only built-in tools."""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess

_WINDOWS_SCRIPT = r"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$n = New-Object System.Windows.Forms.NotifyIcon
$n.Icon = [System.Drawing.SystemIcons]::Information
$n.BalloonTipTitle = $env:BYTE_TITLE
$n.BalloonTipText = $env:BYTE_MESSAGE
$n.Visible = $true
$n.ShowBalloonTip(10000)
Start-Sleep -Seconds 8
$n.Dispose()
"""


def notify(title: str, message: str) -> bool:
    """Show a notification. Returns False if this computer has no way to show one."""
    system = platform.system()
    try:
        if system == "Windows":
            env = dict(os.environ, BYTE_TITLE=title, BYTE_MESSAGE=message)
            subprocess.Popen(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", _WINDOWS_SCRIPT],
                env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return True
        if system == "Darwin":
            script = f"display notification {json.dumps(message)} with title {json.dumps(title)}"
            subprocess.run(["osascript", "-e", script], check=False)
            return True
        if shutil.which("notify-send"):
            subprocess.run(["notify-send", title, message], check=False)
            return True
    except OSError:
        pass
    return False
