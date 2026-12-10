; Adds "在 Terminal 中開啟" to File Explorer's right-click menu (on a folder and
; on a folder's background), for the current user only. Runs after install
; and after each update, so the path always points at the installed exe.
!macro NSIS_HOOK_POSTINSTALL
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInRustTerminal" "" "在 Terminal 中開啟"
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInRustTerminal" "Icon" '"$INSTDIR\Terminal.exe"'
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInRustTerminal\command" "" '"$INSTDIR\Terminal.exe" "--dir=%V"'
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInRustTerminal" "" "在 Terminal 中開啟"
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInRustTerminal" "Icon" '"$INSTDIR\Terminal.exe"'
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInRustTerminal\command" "" '"$INSTDIR\Terminal.exe" "--dir=%V"'
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInRustTerminal" "" "在 Terminal 中開啟"
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInRustTerminal" "Icon" '"$INSTDIR\Terminal.exe"'
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInRustTerminal\command" "" '"$INSTDIR\Terminal.exe" "--dir=%V"'
!macroend

; Removes the menu again. An update may run the old uninstaller first; the
; install hook above then writes the menu back.
!macro NSIS_HOOK_POSTUNINSTALL
  DeleteRegKey HKCU "Software\Classes\Directory\shell\OpenInRustTerminal"
  DeleteRegKey HKCU "Software\Classes\Directory\Background\shell\OpenInRustTerminal"
  DeleteRegKey HKCU "Software\Classes\Drive\shell\OpenInRustTerminal"
!macroend
