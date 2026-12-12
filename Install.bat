@echo off
setlocal
cd /d "%~dp0" || goto fail
py -3.13 --version >nul 2>&1 || (echo Install Python 3.13 from python.org first. & pause & exit /b 1)
set "DEST=%LOCALAPPDATA%\WaveDesk\app"
if not exist "%DEST%" mkdir "%DEST%"
copy /y "WaveDesk.pyw" "%DEST%\WaveDesk.pyw" >nul || goto fail
for %%F in (desktop.py audio_engine.py LICENSE) do copy /y "%%F" "%DEST%\%%F" >nul || goto fail
copy /y "requirements.txt" "%DEST%\requirements.txt" >nul || goto fail
py -3.13 -m venv "%DEST%\.venv" || goto fail
"%DEST%\.venv\Scripts\python.exe" -m pip install --only-binary=:all: -r "%DEST%\requirements.txt" || goto fail
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'WaveDesk.lnk')); $s.TargetPath=Join-Path $env:LOCALAPPDATA 'WaveDesk\app\.venv\Scripts\pythonw.exe'; $s.Arguments=[char]34+(Join-Path $env:LOCALAPPDATA 'WaveDesk\app\WaveDesk.pyw')+[char]34; $s.Save()" || goto fail
start "" "%DEST%\.venv\Scripts\pythonw.exe" "%DEST%\WaveDesk.pyw"
echo WaveDesk installed. Use the desktop shortcut or tray icon.
pause
exit /b 0
:fail
echo Installation failed. Review the error above.
pause
exit /b 1

