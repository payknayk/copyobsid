$s = (New-Object -COM WScript.Shell).CreateShortcut("$env:appdata\Microsoft\Windows\Start Menu\Programs\Startup\clipboard_to_obsidian.lnk")
$s.TargetPath = "C:\Users\spay\1mlo26\mlo26\clipboard_to_obsidian.ahk"
$s.WorkingDirectory = "C:\Users\spay\1mlo26\mlo26"
$s.Save()