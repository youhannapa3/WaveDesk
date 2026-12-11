
<div align="center">

# WaveDesk

**Sound meets desktop.**

A sleek, customizable desktop audio visualizer for Windows.

![Windows](https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge&logo=windows)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![FPS](https://img.shields.io/badge/Up%20to-60%20FPS-9B72CF?style=for-the-badge)

![WaveDesk](assets/banner.png)

*Promotional concept illustration. Actual interface and visuals may differ.*

[Explore Features](#features) • [Installation](#installation) • [About](#why-i-built-wavedesk)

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

- **Fully customizable** — Adjust colors, sensitivity, width and height.
- **Transparent desktop visuals** — Designed to complement your wallpaper.
- **Four visualization styles** — Find the perfect look for your setup.
- **Up to 60 FPS** — Choose between 15, 30 and 60 FPS rendering targets.
- **Gaming-friendly** — Optional automatic suspension during fullscreen or maximized applications.
- **Smart alignment** — Center snapping and alignment guides.
- **Move and resize** — Position the visualizer wherever you want.
- **Modern dark settings panel** — Customize everything from the system tray.
- **Automatic startup** — Optionally launch with Windows.
- **Saved preferences** — Keep your personalized setup.
- **System audio capture** — Reacts to your computer's audio, not your microphone.
- **Free and open source** — Licensed under MIT.

## Designed with performance in mind

Your desktop should look great without getting in the way of your gaming experience.

WaveDesk is designed to minimize unnecessary background activity, with adjustable frame rates, optional silence detection and automatic fullscreen suspension.

Actual resource usage depends on your hardware, visualization style, widget size and selected frame rate.

## Installation

### Requirements

- Windows 11
- Python 3.13
- Internet connection for the initial installation

### Getting started

1. Download and install [Python 3.13](https://www.python.org/downloads/windows/).
2. Download WaveDesk from the [Releases page](https://github.com/youhannapa3/WaveDesk/releases) once a release is available.
3. Extract the downloaded ZIP file.
4. Close any previous WaveDesk instance.
5. Double-click `Install.bat`.
6. Launch WaveDesk using its desktop shortcut.

The installer handles the required Python dependencies in an isolated environment.

Administrator permissions should not be necessary.

### Manual installation

Alternatively, open a terminal inside the extracted WaveDesk folder and run:

```bash
py -3.13 -m pip install -r requirements.txt
py -3.13 WaveDesk.pyw
```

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
- Restart WaveDesk after changing audio output devices.

Error logs can be found at:

`%LOCALAPPDATA%\WaveDesk\error.log`

## Uninstallation

Exit WaveDesk and run `Uninstall.bat` from the extracted folder.

Your saved preferences are retained.

## Project status

WaveDesk is currently an initial release candidate undergoing final Windows installation and runtime testing.

Feedback, bug reports and feature suggestions are welcome.

When reporting an issue, please include your Windows version, Python version, audio device and steps to reproduce the problem. Remove personal information from any shared logs.

## Support the project

WaveDesk is my first public GitHub project, and I'm excited to see where it goes.

If you enjoy using it, consider giving the repository a star, sharing it with someone who loves desktop customization, or contributing your ideas.

Every bit of feedback helps.

## License

WaveDesk is released under the [MIT License](LICENSE).

Third-party dependencies retain their respective licenses.

---

<div align="center">

**WaveDesk**

Your music. Your desktop. Your style.

Made with passion for desktop customization.

</div>
