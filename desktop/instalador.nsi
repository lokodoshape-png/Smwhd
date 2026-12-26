Unicode true
!include MUI2.nsh
Name "SMWHD"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\SMWHD"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define MUI_ICON "assets/smwhd.ico"
!define MUI_UNICON "assets/smwhd.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\SMWHD.exe"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"
!define UK "Software\Microsoft\Windows\CurrentVersion\Uninstall\SMWHD"
Section
  SetOutPath "$INSTDIR"
  File "${EXE}"
  File "/oname=LICENCAS.txt" "${LIC}"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  CreateShortcut "$SMPROGRAMS\SMWHD.lnk" "$INSTDIR\SMWHD.exe"
  CreateShortcut "$DESKTOP\SMWHD.lnk" "$INSTDIR\SMWHD.exe"
  WriteRegStr HKCU "${UK}" "DisplayName" "SMWHD"
  WriteRegStr HKCU "${UK}" "DisplayVersion" "1.0"
  WriteRegStr HKCU "${UK}" "DisplayIcon" "$INSTDIR\SMWHD.exe"
  WriteRegStr HKCU "${UK}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
SectionEnd
Section "Uninstall"
  Delete "$INSTDIR\SMWHD.exe"
  Delete "$INSTDIR\LICENCAS.txt"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\SMWHD.lnk"
  Delete "$DESKTOP\SMWHD.lnk"
  DeleteRegKey HKCU "${UK}"
SectionEnd
