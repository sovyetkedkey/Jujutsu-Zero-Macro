#define MyAppName "JUJUTSU:ZERO Macro"
#define MyAppVersion "3.5"
#define MyAppExeName "JUJUTSUZERO.exe"

[Setup]
AppId={{C93DFF44-23AD-4D7E-9F71-8D3C1C89C8A0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=JUJUTSU:ZERO Macro
DefaultDirName={autopf}\JUJUTSU ZERO Macro
DefaultGroupName={#MyAppName}
UninstallDisplayName={#MyAppName}
OutputDir=installer
OutputBaseFilename=JUJUTSUZERO_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\{#MyAppExeName}
SetupIconFile=app.ico

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "app.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\JUJUTSU:ZERO Macro"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\JUJUTSU:ZERO Macro kaldır"; Filename: "{uninstallexe}"
Name: "{autodesktop}\JUJUTSU:ZERO Macro"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Masaüstü kısayolu oluştur"; GroupDescription: "Ek seçenekler:"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "JUJUTSU:ZERO Macro uygulamasını başlat"; Flags: postinstall nowait skipifsilent
