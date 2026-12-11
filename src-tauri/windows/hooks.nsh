; The app was called "Terminal" before (v0.1.3 and earlier). Installing Winky
; (also as an update) quietly removes that install first, so there aren't two.
; Settings stay: a silent uninstall keeps app data, and the app identifier
; (com.ctliwork.terminal) is unchanged, so Winky finds them where they were.
!macro NSIS_HOOK_PREINSTALL
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Terminal" "UninstallString"
  StrCmp $0 "" +2
  ExecWait '$0 /S'
!macroend

; Adds "在 Winky 中開啟" to File Explorer's right-click menu (on a folder, a
; folder's background and a drive), for the current user only. Runs after
; install and after each update, so the path always points at the installed exe.
!macro NSIS_HOOK_POSTINSTALL
  DeleteRegKey HKCU "Software\Classes\Directory\shell\OpenInRustTerminal"
  DeleteRegKey HKCU "Software\Classes\Directory\Background\shell\OpenInRustTerminal"
  DeleteRegKey HKCU "Software\Classes\Drive\shell\OpenInRustTerminal"
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInWinky" "" "在 Winky 中開啟"
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInWinky" "Icon" '"$INSTDIR\Winky.exe"'
  WriteRegStr HKCU "Software\Classes\Directory\shell\OpenInWinky\command" "" '"$INSTDIR\Winky.exe" "--dir=%V"'
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInWinky" "" "在 Winky 中開啟"
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInWinky" "Icon" '"$INSTDIR\Winky.exe"'
  WriteRegStr HKCU "Software\Classes\Directory\Background\shell\OpenInWinky\command" "" '"$INSTDIR\Winky.exe" "--dir=%V"'
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInWinky" "" "在 Winky 中開啟"
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInWinky" "Icon" '"$INSTDIR\Winky.exe"'
  WriteRegStr HKCU "Software\Classes\Drive\shell\OpenInWinky\command" "" '"$INSTDIR\Winky.exe" "--dir=%V"'
  ; Makes Windows drop cached icons so the new name and icon show right away.
  ExecWait '"$SYSDIR\ie4uinit.exe" -show'
!macroend

; Removes the menu again. An update may run the old uninstaller first; the
; install hook above then writes the menu back.
!macro NSIS_HOOK_POSTUNINSTALL
  DeleteRegKey HKCU "Software\Classes\Directory\shell\OpenInWinky"
  DeleteRegKey HKCU "Software\Classes\Directory\Background\shell\OpenInWinky"
  DeleteRegKey HKCU "Software\Classes\Drive\shell\OpenInWinky"
!macroend
