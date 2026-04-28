#Persistent
#SingleInstance Force
#Warn

#Define OBSIDIAN_PATH "C:\Users\spay\1mlo26\mlo26"
#Define LOG_FILE OBSIDIAN_PATH "\clipboard_log.txt"

SetTimer, WatchClipboard, 500
global lastClipboard := ""
global lastImage := ""

WriteLog(message) {
    logEntry := FormatTime, logTime, , dd-MM-yyyy HH:mm:ss
    logEntry := logTime . " | " . message . "`n"
    FileAppend, %logEntry%, %LOG_FILE%
}

WriteLog("Script started")

WatchClipboard:
    if IsImageInClipboard() {
        ClipboardImage := GetClipboardImage()
        if (ClipboardImage != lastImage and ClipboardImage != 0) {
            lastImage := ClipboardImage
            lastClipboard := ""
            WriteLog("Image detected")
            WriteImageToDailyNote()
        }
    } else {
        ClipboardNow := Clipboard
        if (ClipboardNow != lastClipboard and ClipboardNow != "") {
            lastClipboard := ClipboardNow
            lastImage := 0
            WriteLog("Text detected: " . SubStr(ClipboardNow, 1, 50))
            WriteToDailyNote(ClipboardNow)
        }
    }
return

IsImageInClipboard() {
    if !DllCall("OpenClipboard", "Ptr", 0) {
        WriteLog("Failed to open clipboard")
        return false
    }
    fmt := DllCall("GetClipboardData", "uint", 2)
    DllCall("CloseClipboard")
    return (fmt != 0)
}

GetClipboardImage() {
    if !DllCall("OpenClipboard", "Ptr", 0)
        return 0
    hBitmap := DllCall("GetClipboardData", "uint", 2)
    DllCall("CloseClipboard")
    return hBitmap
}

WriteToDailyNote(content) {
    try {
        FormatTime, dateStr, , dd-MM-yyyy
        FormatTime, timeStr, , HH:mm:ss
        filePath := OBSIDIAN_PATH . "\" . dateStr . ".md"

        if FileExist(filePath) {
            FileRead, existingContent, %filePath%
        } else {
            existingContent := ""
        }

        entryLine := "`n- **[" . timeStr . "]** " . content
        newContent := existingContent . entryLine

        File := FileOpen(filePath, "w", "UTF-8")
        if File {
            File.Write(newContent)
            File.Close()
            WriteLog("Text saved to " . dateStr . ".md")
        } else {
            WriteLog("Failed to write to " . filePath)
        }
    } catch e {
        WriteLog("Error in WriteToDailyNote: " . e.Message)
    }
}

WriteImageToDailyNote() {
    try {
        FormatTime, dateStr, , dd-MM-yyyy
        FormatTime, timeStr, , HH-mm-ss
        imgFolder := OBSIDIAN_PATH . "\attachments"
        imgPath := imgFolder . "\" . dateStr . "_" . timeStr . ".png"
        filePath := OBSIDIAN_PATH . "\" . dateStr . ".md"
        
        if !FileExist(imgFolder) {
            FileCreateDir, %imgFolder%
        }
        
        psScript := "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::GetImage().Save('" . imgPath . "', [System.Drawing.Imaging.ImageFormat]::Png)"
        psPath := OBSIDIAN_PATH . "\save_image.ps1"
        
        FileDelete, %psPath%
        FileAppend, %psScript%, %psPath%
        RunWait, %comspec% /c powershell.exe -ExecutionPolicy Bypass -File "%psPath%", , Hide
        FileDelete, %psPath%
        
        Sleep, 500
        
        if FileExist(imgPath) {
            if FileExist(filePath) {
                FileRead, existingContent, %filePath%
            } else {
                existingContent := ""
            }
            
            entryLine := "`n- **[" . timeStr . "]** ![](../attachments/" . dateStr . "_" . timeStr . ".png)"
            newContent := existingContent . entryLine
            
            File := FileOpen(filePath, "w", "UTF-8")
            if File {
                File.Write(newContent)
                File.Close()
                WriteLog("Image saved to " . dateStr . ".md")
            } else {
                WriteLog("Failed to write image entry to " . filePath)
            }
        } else {
            WriteLog("Image file not created: " . imgPath)
        }
    } catch e {
        WriteLog("Error in WriteImageToDailyNote: " . e.Message)
    }
}