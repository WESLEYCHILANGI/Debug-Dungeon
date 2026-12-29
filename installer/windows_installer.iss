; Inno Setup script for Debug Dungeon: The ElePHPant's Quest
; Build with the free Inno Setup compiler (https://jrsoftware.org/isdl.php):
;     iscc installer\windows_installer.iss
; Produces installer\Output\DebugDungeon-Setup.exe — a standard Windows
; installer with Start-menu + optional desktop shortcut and an uninstaller.
; It bundles the vendored PHP, so the target machine needs nothing installed.

#define AppName "Debug Dungeon"
#define AppVersion "1.0.0"
#define AppExe "DebugDungeon.exe"

[Setup]
AppId={{B17E9A2C-1D4E-4E7A-9E11-DEBUGDUNGEON01}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Debug Dungeon Team
DefaultDirName={autopf}\Debug Dungeon
DefaultGroupName=Debug Dungeon
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=DebugDungeon-Setup
; Per-user install needs no admin rights; switch to admin for all-users.
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
; Ship the entire PyInstaller onedir output (exe + _internal with PHP + content)
Source: "..\dist\DebugDungeon\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\Debug Dungeon"; Filename: "{app}\{#AppExe}"
Name: "{group}\Uninstall Debug Dungeon"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Debug Dungeon"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch Debug Dungeon"; Flags: nowait postinstall skipifsilent
