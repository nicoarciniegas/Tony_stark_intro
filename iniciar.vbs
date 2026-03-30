Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
WshShell.Run """" & scriptDir & "\.venv\Scripts\pythonw.exe"" """ & scriptDir & "\main.py""", 0, False
Set WshShell = Nothing
Set fso = Nothing
