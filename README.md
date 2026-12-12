 <div align="center">

# WaveDesk

**Sound meets desktop.**

Bring your desktop to life with customizable audio-reactive visuals.

![Windows](https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge&logo=windows)
![Plug & Play](https://img.shields.io/badge/Plug%20%26-Play-8055BD?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![FPS](https://img.shields.io/badge/Up%20to-60%20FPS-9B72CF?style=for-the-badge)

![WaveDesk](assets/banner.png)

*Promotional concept illustration. Actual interface and visuals may differ.*

[![Download WaveDesk](https://img.shields.io/badge/Download-WaveDesk-8055BD?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/youhannapa3/WaveDesk/releases/latest)

**Download. Launch. Make it yours.**

[Explore Features](#features) • [Quick Start](#quick-start) • [About](#why-i-built-wavedesk)

</div>

---

## Why I built WaveDesk

It all started with something simple: I wanted a clean audio visualizer for my desktop.

After searching through different applications, I struggled to find something that was simple, customizable, visually appealing and easy to use without unnecessary complexity.

So I decided to build my own.

WaveDesk is the result of experimenting, designing, testing and refining something I genuinely wanted to use on my own PC.

What started as a small personal project became something I wanted to share with everyone.

No subscriptions. No unnecessary clutter. Just your music, your desktop, and your style.

## Choose your style

![Visualization styles](assets/styles.png)

*Illustrative previews of the four visualization styles.*

| Style | Description |
| --- | --- |
| Smooth Waveform | A clean, flowing audio-reactive wave |
| Minimal Bars | A modern, minimal frequency spectrum |
| Floating Dots | A subtle and elegant particle-style visualization |
| Symmetrical Spectrum | A balanced, dynamic audio spectrum |

## Features

- **Plug & Play** — Download, extract and launch.
- **Fully customizable** — Adjust colors, sensitivity, width and height.
- **Transparent desktop visuals** — Designed to complement your wallpaper.
- **Four visualization styles** — Find the perfect look for your setup.
- **Up to 60 FPS** — Choose between 15, 30 and 60 FPS rendering targets.
- **Gaming-friendly** — Optional automatic suspension during fullscreen or maximized applications.
- **Smart alignment** — Center snapping and alignment guides.
- **Move and resize** — Position the visualizer to suit your desktop.
- **Modern dark settings panel** — Customize everything from the system tray.
- **Automatic startup** — Optionally launch with Windows.
- **Saved preferences** — Keep your personalized setup.
- **System audio capture** — Reacts to your computer's audio, not your microphone.
- **Free and open source** — Licensed under MIT.

## Designed with performance in mind

Your desktop should look great without getting in the way of your gaming experience.

WaveDesk is designed to minimize unnecessary background activity, with adjustable frame rates, optional silence detection and automatic fullscreen suspension.

Actual resource usage depends on your hardware, visualization style, widget size and selected frame rate.

## Quick Start

Getting started takes just a few simple steps.

1. Download **WaveDesk-Portable.zip** from the [latest release](https://github.com/youhannapa3/WaveDesk/releases/latest).
2. Extract the ZIP to your preferred location.
3. Double-click **WaveDesk.exe**.
4. Play your favorite music and enjoy.

No installation. No complicated setup. Just plug and play.

### System Requirements

- Windows 11 (64-bit)

## Make it yours

Right-click the WaveDesk icon in your Windows system tray to access its controls.

- Change visualization styles.
- Customize colors and sensitivity.
- Adjust size and position.
- Center the visualizer.
- Configure performance settings.
- Enable automatic startup.

Press **Ctrl + Alt + V** to toggle move and resize mode.

Lock the position when finished to restore transparency and desktop-level placement.

WaveDesk is a standalone desktop widget, not a Wallpaper Engine plugin.

## Troubleshooting

If the visualizer is not reacting to audio:

- Make sure audio is playing through your default Windows output device.
- Check whether fullscreen suspension is active.
- Allow a few seconds for WaveDesk to follow a new default output device.

Error logs can be found at:

`%LOCALAPPDATA%\WaveDesk\error.log`

## Removing WaveDesk

Disable automatic startup if enabled, exit WaveDesk through the system tray and delete the extracted portable folder.

Saved preferences may remain on your computer.

## Project status

WaveDesk is an independently developed open-source project.

Feedback, bug reports and feature suggestions are welcome.

When reporting an issue, please include your WaveDesk version, Windows version, audio device and steps to reproduce the problem. Remove personal information from any shared logs.

## Support the project

WaveDesk is my first public GitHub project, and I'm excited to see where it goes.

If you enjoy using it, consider giving the repository a star, sharing it with someone who loves desktop customization, or contributing your ideas.

Every bit of feedback helps.

## License

WaveDesk is released under the [MIT License](LICENSE).

Third-party dependencies retain their respective licenses. WaveDesk uses pystray 0.19.5 under LGPLv3. The portable package includes its source, notices and instructions for rebuilding with a modified library in Third-Party-Licenses.

## Building 1.1.1

On Windows x64 with Python 3.13.17 and Tk, run these commands from this source folder in PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r build-requirements.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name WaveDesk --version-file version.txt --icon assets/WaveDesk.ico --collect-data soundcard --hidden-import pystray._win32 WaveDesk.pyw
.\.venv\Scripts\python.exe package.py
```

Run `WaveDesk.exe --self-test` for an offline check. Add `--check-audio` to exercise the Windows default output. Exit code zero indicates success. The source installer requires the Python launcher and Python 3.13. The portable ZIP needs neither.

---

<div align="center">

**WaveDesk**

Your music. Your desktop. Your style.

Made with passion for desktop customization.

</div>

