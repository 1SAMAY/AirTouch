# AirTouch

Control your PC with hand gestures from your webcam.

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-00C853?style=for-the-badge)](https://github.com/1SAMAY/AirTouch/archive/refs/heads/main.zip)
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

1. Open the project folder.
2. Double-click `start_airtouch.bat`.
3. Wait for the first run to download the hand-tracking model.
4. Allow camera access when Windows asks.
5. Keep the AirTouch window open while using gestures.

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

The launcher installs dependencies the first time it runs.

If you want to install manually:

```bat
python -m pip install -r requirements.txt
```

## Run

```bat
start_airtouch.bat
```

## Notes

- Allow camera access when prompted.
- On Windows, PyAutoGUI controls the mouse and keyboard globally.
- If the webcam does not open, change `camera_index` in `airtouch/app.py`.
- The first run downloads the hand-tracking model into `models/hand_landmarker.task`.

## Troubleshooting

- If the app opens but gestures feel too sensitive, move your hand more slowly.
- If a gesture does not trigger, hold the pose steady for a fraction of a second.
- If the camera feed is blank, make sure no other app is using the webcam.
- Press `q` in the AirTouch window to quit.

## Project Structure

- `main.py` - entry point
- `airtouch/app.py` - webcam loop and gesture actions
- `airtouch/gestures.py` - finger detection and gesture classification
- `start_airtouch.bat` - one-click launcher
- `assets/airtouch-demo.svg` - README demo graphic
