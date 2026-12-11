# WaveDesk

![WaveDesk promotional concept](assets/banner.png)

*Promotional concept illustration; actual interface and visuals may differ.*

**Sound meets desktop.**

A customizable desktop audio visualizer for Windows 11. Give your wallpaper a rhythm of its own, with transparent visuals and a compact dark settings panel.

![WaveDesk style illustrations](assets/styles.png)

## Features

- Four styles: smooth waveform (spectrum-driven), minimal bars, floating dots and symmetrical spectrum.
- System audio capture through WASAPI loopback, not microphone input.
- Custom colors, sensitivity, width and height.
- Drag to move or resize, with monitor-center snapping and alignment guides.
- 15, 30 or 60 FPS; optional silence hiding and suspension when the foreground application is fullscreen or maximized.
- System tray settings, saved preferences and optional startup at sign-in.

Designed to minimize background work, particularly while gaming. CPU usage varies by style, size, frame rate and hardware; no universal CPU benchmark is claimed. The 60 FPS setting is a rendering target, not a guaranteed audio sampling rate.

## Installation (Windows 11, Python 3.13)

1. Install [Python 3.13 for Windows](https://www.python.org/downloads/windows/).
2. Download the release ZIP and extract it.
3. Exit any previous WaveDesk instance, then double-click `Install.bat`.
4. Open WaveDesk from its desktop shortcut. The installer installs dependencies into an isolated virtual environment; internet access is required for the first installation.

No administrator permissions should be necessary. Alternatively, run `py -3.13 -m pip install -r requirements.txt` and `py -3.13 WaveDesk.pyw` from the extracted directory.

## Controls

Right-click the WaveDesk tray icon (look under the hidden icons arrow) to open settings, switch styles, move/resize, center horizontally, enable startup or exit. Ctrl+Alt+V toggles move/resize mode. Lock the position to restore transparency and desktop-level placement. The widget is a desktop-level window, not a Wallpaper Engine plugin.

## Troubleshooting

If there is no animation, play audio through the default Windows output device and check whether fullscreen suspension is active. Restart WaveDesk after changing output devices. If necessary, check `%LOCALAPPDATA%\WaveDesk\error.log`. To remove the app, exit it and run `Uninstall.bat` from the extracted folder. Settings are retained.

## Status and contributions

Initial release candidate. Windows installer and runtime need final testing. The graphics above are style illustrations, not captured application screenshots. Bug reports and contributions are welcome. Include Windows version, Python version, audio device and steps to reproduce; remove personal information from logs.

## License

MIT for WaveDesk's original code, subject to confirmation by the project owner. Dependencies retain their own licenses.
