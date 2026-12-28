Unicode true
!include MUI2.nsh
!include LogicLib.nsh
!define NOME "Ricky World"
!define VER "0.9.5"
!define UK "Software\Microsoft\Windows\CurrentVersion\Uninstall\RickyWorld"
Name "${NOME}"
OutFile "${SAIDA}"
InstallDir "$LOCALAPPDATA\Programs\Ricky World"
InstallDirRegKey HKCU "${UK}" "InstallLocation"
RequestExecutionLevel user
SetCompressor /SOLID lzma
ManifestDPIAware true
VIProductVersion "0.9.5.0"
VIAddVersionKey /LANG=1046 "ProductName" "${NOME}"
VIAddVersionKey /LANG=1046 "CompanyName" "Rafiux"
VIAddVersionKey /LANG=1046 "FileDescription" "Instalador do ${NOME}"
VIAddVersionKey /LANG=1046 "FileVersion" "${VER}"
VIAddVersionKey /LANG=1046 "ProductVersion" "${VER}"
VIAddVersionKey /LANG=1046 "LegalCopyright" "(c) 2026 Rafiux"
!define MUI_ICON "ricky.ico"
!define MUI_UNICON "ricky.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "lado.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP "topo.bmp"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Bem-vindo ao Ricky World!"
!define MUI_WELCOMEPAGE_TEXT "Este assistente instala o Ricky World ${VER} no seu computador.$\r$\n$\r$\nNão precisa de senha de administrador. Se você já tem uma versão instalada, ela será atualizada e seus saves continuam.$\r$\n$\r$\nClique em Próximo para continuar."
!define MUI_FINISHPAGE_TITLE "Tudo pronto!"
!define MUI_FINISHPAGE_TEXT "O Ricky World foi instalado. Bom jogo!"
!define MUI_FINISHPAGE_RUN "$INSTDIR\RickyWorld.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Jogar agora"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

; não deixa trocar o jogo com ele aberto
!macro FECHADO un
Function ${un}Fechado
  ${If} ${FileExists} "$INSTDIR\RickyWorld.exe"
    de_novo:
    ClearErrors
    FileOpen $0 "$INSTDIR\RickyWorld.exe" a
    ${If} ${Errors}
      MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "O Ricky World está aberto. Feche o jogo e clique em Repetir." /SD IDCANCEL IDRETRY de_novo
      Abort
    ${EndIf}
    FileClose $0
  ${EndIf}
FunctionEnd
!macroend
!insertmacro FECHADO ""
!insertmacro FECHADO "un."

Section "Ricky World (obrigatório)" S1
  SectionIn RO
  Call Fechado
  SetOutPath "$INSTDIR"
  File "/oname=RickyWorld.exe" "${EXE}"
  File "ricky.ico"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  CreateShortcut "$SMPROGRAMS\Ricky World.lnk" "$INSTDIR\RickyWorld.exe" "" "$INSTDIR\ricky.ico"
  WriteRegStr HKCU "${UK}" "DisplayName" "${NOME}"
  WriteRegStr HKCU "${UK}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${UK}" "Publisher" "Rafiux"
  WriteRegStr HKCU "${UK}" "DisplayIcon" "$INSTDIR\ricky.ico"
  WriteRegStr HKCU "${UK}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UK}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegDWORD HKCU "${UK}" "NoModify" 1
  WriteRegDWORD HKCU "${UK}" "NoRepair" 1
  SectionGetSize ${S1} $0
  WriteRegDWORD HKCU "${UK}" "EstimatedSize" $0
SectionEnd
Section "Atalho na área de trabalho"
  CreateShortcut "$DESKTOP\Ricky World.lnk" "$INSTDIR\RickyWorld.exe" "" "$INSTDIR\ricky.ico"
SectionEnd

Section "-Icones" ; avisa o Windows para recarregar os ícones guardados
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
SectionEnd

; os saves ficam em AppData\Roaming\Godot\app_userdata\Ricky World e não são apagados
Section "Uninstall"
  Call un.Fechado
  Delete "$INSTDIR\RickyWorld.exe"
  Delete "$INSTDIR\ricky.ico"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Ricky World.lnk"
  Delete "$DESKTOP\Ricky World.lnk"
  DeleteRegKey HKCU "${UK}"
SectionEnd
