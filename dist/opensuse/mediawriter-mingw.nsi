; NSIS installer for the MinGW build of openSUSE Media Writer
;
; makensis -DBUNDLEDIR=<dir with mediawriter.exe and all its dependencies>
;          -DOUTFILE=<installer.exe> -DVERSIONMAJOR=5 -DVERSIONMINOR=3 -DVERSIONBUILD=50
;          -DICONFILE=<mediawriter.ico> -DLICENSEFILE=<LICENSE.GPL-2>
;          mediawriter-mingw.nsi

Unicode true
SetCompressor /SOLID lzma

!define APPNAME     "openSUSE Media Writer"
!define COMPANYNAME "openSUSE Project"
!define DESCRIPTION "Tool to write openSUSE images to flash drives"
!define HELPURL     "https://build.opensuse.org/package/show/home:bmwiedemannai:mediawriter/mediawriter"
!define ABOUTURL    "https://get.opensuse.org"
!define UNINSTKEY   "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"

Name "${APPNAME}"
OutFile "${OUTFILE}"
InstallDir "$PROGRAMFILES64\${APPNAME}"
RequestExecutionLevel admin
BrandingText "${APPNAME} ${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"

VIProductVersion "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}.0"
VIAddVersionKey "ProductName" "${APPNAME}"
VIAddVersionKey "CompanyName" "${COMPANYNAME}"
VIAddVersionKey "FileDescription" "${DESCRIPTION}"
VIAddVersionKey "FileVersion" "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"
VIAddVersionKey "LegalCopyright" "GPL-2.0-or-later"

!define MUI_ICON "${ICONFILE}"
!define MUI_UNICON "${ICONFILE}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\mediawriter.exe"

!insertmacro MUI_PAGE_LICENSE "${LICENSEFILE}"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
    ${IfNot} ${RunningX64}
        MessageBox MB_ICONSTOP "${APPNAME} requires a 64-bit version of Windows."
        Abort
    ${EndIf}
    SetShellVarContext all
    SetRegView 64
FunctionEnd

Function un.onInit
    SetShellVarContext all
    SetRegView 64
FunctionEnd

Section "install"
    ; remove files of a previous installation
    RMDir /r "$INSTDIR"
    SetOutPath "$INSTDIR"
    File /r "${BUNDLEDIR}\*.*"
    WriteUninstaller "$INSTDIR\uninstall.exe"

    CreateShortCut "$SMPROGRAMS\${APPNAME}.lnk" "$INSTDIR\mediawriter.exe" "" "$INSTDIR\mediawriter.exe" 0

    WriteRegStr HKLM "${UNINSTKEY}" "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "${UNINSTKEY}" "UninstallString" "$\"$INSTDIR\uninstall.exe$\""
    WriteRegStr HKLM "${UNINSTKEY}" "QuietUninstallString" "$\"$INSTDIR\uninstall.exe$\" /S"
    WriteRegStr HKLM "${UNINSTKEY}" "InstallLocation" "$\"$INSTDIR$\""
    WriteRegStr HKLM "${UNINSTKEY}" "DisplayIcon" "$\"$INSTDIR\mediawriter.exe$\""
    WriteRegStr HKLM "${UNINSTKEY}" "Publisher" "${COMPANYNAME}"
    WriteRegStr HKLM "${UNINSTKEY}" "HelpLink" "${HELPURL}"
    WriteRegStr HKLM "${UNINSTKEY}" "URLInfoAbout" "${ABOUTURL}"
    WriteRegStr HKLM "${UNINSTKEY}" "DisplayVersion" "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"
    WriteRegDWORD HKLM "${UNINSTKEY}" "VersionMajor" ${VERSIONMAJOR}
    WriteRegDWORD HKLM "${UNINSTKEY}" "VersionMinor" ${VERSIONMINOR}
    WriteRegDWORD HKLM "${UNINSTKEY}" "NoModify" 1
    WriteRegDWORD HKLM "${UNINSTKEY}" "NoRepair" 1
SectionEnd

Section "uninstall"
    Delete "$SMPROGRAMS\${APPNAME}.lnk"
    RMDir /r "$INSTDIR"
    DeleteRegKey HKLM "${UNINSTKEY}"
SectionEnd
