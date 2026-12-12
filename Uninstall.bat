@echo off
echo Exit WaveDesk from its tray icon before continuing.
pause
powershell -NoProfile -Command "Remove-Item -LiteralPath ([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'WaveDesk.lnk')) -ErrorAction SilentlyContinue"
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\WaveDesk.cmd" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\WaveDesk.cmd"
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\WaveDesk.lnk" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\WaveDesk.lnk"
if exist "%LOCALAPPDATA%\WaveDesk\app" rmdir /s /q "%LOCALAPPDATA%\WaveDesk\app"
if exist "%LOCALAPPDATA%\WaveDesk\app" (echo Removal incomplete. Close WaveDesk and retry. & pause & exit /b 1)
echo Application removed. Your settings remain in LocalAppData\WaveDesk.
pause

