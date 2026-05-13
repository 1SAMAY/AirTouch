# AirTouch

Control your PC with hand gestures from your webcam.

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-00C853?style=for-the-badge)](https://github.com/1SAMAY/AirTouch/archive/refs/heads/main.zip)
[![GitHub Release](https://img.shields.io/badge/GitHub-Release-111827?style=for-the-badge)](https://github.com/1SAMAY/AirTouch/releases)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

## Overview

AirTouch is a webcam-based hand gesture controller built with Python, OpenCV, MediaPipe, and PyAutoGUI.

It lets you:

- Move the mouse with your hand
- Left click and double click
- Scroll with finger gestures
- Trigger back, desktop, and app-switch actions
- Use your webcam as a gesture input device

## Preview

![AirTouch Demo](assets/airtouch-demo.svg)

## Quick Start

### Run From Source

1. Download or clone the repository.
2. Open the project folder.
3. Install dependencies:

```bat
python -m pip install -r requirements.txt
```

4. Run the app:

```bat
python main.py
```

### Run From Release ZIP

1. Download the release ZIP from GitHub Releases.
2. Extract the ZIP file.
3. Run `AirTouch.exe` if you are using a packaged release.

## System Requirements

- Windows 10 or Windows 11
- Webcam
- Python 3.x if running from source
- Camera permission enabled for the app

## Features

- Cursor movement with index finger tracking
- Single and double click support
- Two-finger scrolling
- Open hand to fist back gesture
- Open hand twice for show desktop
- Three-finger app switching
- Left swipe navigation
- Gesture smoothing for a more natural feel

## Notes

- The first run may download the hand tracking model into `models/hand_landmarker.task`.
- Keep the AirTouch window open while using gestures.
- Press `q` in the app window to quit.
- If the webcam does not open, change `camera_index` in `airtouch/app.py`.

## Troubleshooting

- If gestures feel too sensitive, move your hand more slowly.
- If a gesture does not trigger, hold the pose steady briefly.
- If the camera feed is blank, make sure no other app is using the webcam.
- If the app cannot start, check that the model file and camera permissions are available.

## Project Structure

- `main.py` - entry point
- `airtouch/app.py` - webcam loop and gesture actions
- `airtouch/gestures.py` - finger detection and gesture classification
- `start_airtouch.bat` - one-click Windows launcher
- `install_startup.ps1` - optional startup helper
- `models/` - hand tracking model assets
- `assets/` - README images and artwork

## License

This project is for personal and educational use unless a license is added later.
