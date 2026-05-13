# AirTouch

Control your PC with hand gestures from your webcam.

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-00C853?style=for-the-badge)](https://github.com/1SAMAY/AirTouch/archive/refs/heads/main.zip)
[![Installer](https://img.shields.io/badge/Windows-Installer-6f42c1?style=for-the-badge)](#release-build)
[![Live Demo](https://img.shields.io/badge/Live-Demo-00A3FF?style=for-the-badge)](#demo)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-111827?style=for-the-badge)](https://github.com/1SAMAY/AirTouch)

## Overview

AirTouch is a Python webcam controller that uses MediaPipe Hands, OpenCV, and PyAutoGUI to turn hand gestures into mouse and system actions.

### What it can do

- Move the cursor with one finger
- Left click and double click
- Scroll with two fingers
- Go back with an open-hand-to-fist gesture
- Show desktop with an open hand twice
- Switch apps with three fingers
- Go to the previous page with a left swipe

## Demo

![AirTouch Demo](assets/airtouch-demo.svg)

## Quick Start

1. Download the ZIP from the button above.
2. Extract the folder anywhere on your PC.
3. Open a terminal in the project folder.
4. Install dependencies:

```bat
python -m pip install -r requirements.txt
```

5. Run the app:

```bat
python main.py
```

6. Allow camera access when Windows asks.
7. Keep the AirTouch window open while using gestures.

For a real software-style release, build the exe and installer below.

## Controls

| Gesture | Fingers | Result |
| -- | -- | -- |
| Move Cursor | Index only | Move the mouse pointer |
| Left Click | Thumb + index touch once | Left click |
| Double Click | Thumb + index touch twice quickly | Double click |
| Scroll | Index + middle up | Scroll up and down |
| Back | Open hand then fist | Go back |
| Show Desktop | Open hand twice quickly | Show desktop |
| Alt + Tab | Three fingers up | Switch apps |
| Previous Page | Swipe left with open hand | Go to previous page |

## How To Use

### Move Cursor
- Show only your index finger.
- Move your hand to move the mouse pointer.

### Left Click
- Touch your thumb and index finger together once.
- Keep the other fingers down.
- The app will left click.

### Double Click
- Do the thumb-and-index pinch twice quickly.
- Use two short taps.
- The app will double click.

### Scroll
- Raise your index finger and middle finger.
- Keep the ring and pinky fingers down.
- Move your hand up or down to scroll.

### Back
- Show an open hand.
- Then close it into a fist quickly.
- The app will go back.

### Show Desktop
- Open your hand.
- Close it.
- Open it again quickly.
- The app will show the desktop.

### Alt + Tab
- Raise three fingers: index, middle, and ring.
- Keep thumb and pinky down.
- The app will switch apps.

### Previous Page
- Show an open hand.
- Swipe your hand quickly to the left.
- The app will go to the previous page.

## Install

If you want to install manually:

```bat
python -m pip install -r requirements.txt
```

## Run

```bat
python main.py
```

## Release Build

To create a single Windows executable:

```bat
python -m pip install pyinstaller
python build_exe.py
```

The packaged app is written to `dist/AirTouch.exe`.

To create the installer as well:

```bat
python build_release.py
```

If Inno Setup is installed, the installer is written to `installer/Output`.

The release package includes:

- `models/` for the hand tracking model
- `assets/` for the logo and demo artwork
- `icons/` for app icons
- `config/` for default settings
- DLLs and camera/runtime dependencies are bundled into the exe by PyInstaller

## Notes

- Allow camera access when prompted.
- On Windows, PyAutoGUI controls the mouse and keyboard globally.
- If the webcam does not open, change `camera_index` in `airtouch/app.py`.
- The first run downloads the hand-tracking model into `models/hand_landmarker.task`.
- The packaged release uses `icon.ico` and includes `assets/airtouch-logo.png`.

## Troubleshooting

- If the app opens but gestures feel too sensitive, move your hand more slowly.
- If a gesture does not trigger, hold the pose steady for a fraction of a second.
- If the camera feed is blank, make sure no other app is using the webcam.
- Press `q` in the AirTouch window to quit.

## Project Structure

- `main.py` - entry point
- `build_exe.py` - PyInstaller build script
- `build_release.py` - builds the exe and installer
- `airtouch/app.py` - webcam loop and gesture actions
- `airtouch/gestures.py` - finger detection and gesture classification
- `icon.ico` - application icon
- `installer/AirTouch.iss` - Inno Setup project
- `assets/airtouch-demo.svg` - README demo graphic
- `assets/airtouch-logo.png` - AirTouch logo artwork
- `config/defaults.json` - default runtime settings
- `icons/airtouch.ico` - icon asset copy
