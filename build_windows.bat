@echo off
setlocal
cd /d "%~dp0"
echo JUJUTSU:ZERO Macro v3.5 - Windows build
py -3.13 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3.13 x64 bulunamadi. Python 3.13 x64 kurun.
  pause
  exit /b 1
)
py -3.13 -m pip install --use-feature=truststore -r requirements.txt
if errorlevel 1 (
  echo Gerekli paketler kurulamadi.
  pause
  exit /b 1
)
py -3.13 -m PyInstaller --noconfirm --clean --onefile --windowed --name JUJUTSUZERO --icon app.ico --version-file version_info.txt MahitoRaid.py
if errorlevel 1 (
  echo EXE olusturulamadi.
  pause
  exit /b 1
)
echo.
echo EXE hazir: dist\JUJUTSUZERO.exe
where ISCC.exe >nul 2>&1
if not errorlevel 1 (
  ISCC.exe MahitoRaidSetup.iss
  if errorlevel 1 echo Inno Setup paketi olusturulamadi.
) else (
  echo Inno Setup 6 bulunamadi. Kurulum EXE'si icin Inno Setup kurup bu dosyayi tekrar calistirin.
)
pause
