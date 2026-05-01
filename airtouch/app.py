from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path
import math
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
import pyautogui
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

from .gestures import GestureHistory, GestureSnapshot, GestureType, classify_gesture, finger_states, palm_center, pinch_strength

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

MODEL_URL = "https://storage.googleapis.com/mediapipe-assets/hand_landmarker.task"
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "hand_landmarker.task"

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]


@dataclass
class AppConfig:
    camera_index: int = 0
    screen_margin: int = 120
    smooth_factor: float = 0.22
    scroll_amount: int = 120
    back_window_s: float = 1.0
    tap_window_s: float = 0.45
    open_hand_window_s: float = 1.0
    swipe_window_s: float = 0.35
    swipe_threshold_px: int = 140


def ensure_model_file() -> Path:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not MODEL_PATH.exists():
        print("Downloading MediaPipe hand model...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    return MODEL_PATH


class AirTouchApp:
    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or AppConfig()
        self.screen_w, self.screen_h = pyautogui.size()
        self.history = GestureHistory()
        self.prev_cursor: tuple[int, int] | None = None
        self.draw_points: list[tuple[int, int]] = []
        self.last_snapshot: GestureSnapshot | None = None
        self.model_path = ensure_model_file()
        self.hand_landmarker = self._create_landmarker()
        self.current_gesture: GestureType | None = None
        self.gesture_started_at = 0.0
        self.last_open_time = 0.0
        self.last_scroll_y: int | None = None
        self.open_hand_active = False
        self.open_hand_started_at = 0.0
        self.open_hand_pending = False
        self.open_hand_pending_at = 0.0
        self.left_click_active = False
        self.left_click_started_at = 0.0
        self.left_click_pending = False
        self.left_click_pending_at = 0.0
        self.swipe_points: deque[tuple[float, int]] = deque(maxlen=12)
        self.swipe_active = False

    def _create_landmarker(self):
        base_options = mp_python.BaseOptions(model_asset_path=str(self.model_path))
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        return vision.HandLandmarker.create_from_options(options)

    @staticmethod
    def _distance(a: tuple[int, int], b: tuple[int, int]) -> float:
        return math.hypot(a[0] - b[0], a[1] - b[1])

    def _gesture_is_stable(self, gesture: GestureType, seconds: float) -> bool:
        now = time.time()
        if self.current_gesture != gesture:
            self.current_gesture = gesture
            self.gesture_started_at = now
            return False
        return (now - self.gesture_started_at) >= seconds

    def _move_cursor(self, x: int, y: int) -> None:
        margin = self.config.screen_margin
        x = max(margin, min(x, self.screen_w - margin))
        y = max(margin, min(y, self.screen_h - margin))
        if self.prev_cursor is None:
            self.prev_cursor = (x, y)
        else:
            px, py = self.prev_cursor
            x = int(px + (x - px) * self.config.smooth_factor)
            y = int(py + (y - py) * self.config.smooth_factor)
            self.prev_cursor = (x, y)
        pyautogui.moveTo(x, y, duration=0)

    def _click(self) -> None:
        pyautogui.click()

    def _double_click(self) -> None:
        pyautogui.doubleClick()

    def _scroll(self, direction: int) -> None:
        pyautogui.scroll(direction * self.config.scroll_amount)

    def _back(self) -> None:
        pyautogui.hotkey("alt", "left")

    def _show_desktop(self) -> None:
        pyautogui.hotkey("win", "d")

    def _alt_tab(self) -> None:
        pyautogui.hotkey("alt", "tab")

    def _previous_page(self) -> None:
        pyautogui.hotkey("alt", "left")

    def _draw_landmarks(self, frame: np.ndarray, landmarks: list) -> None:
        h, w, _ = frame.shape
        points: list[tuple[int, int]] = []
        for lm in landmarks:
            points.append((int(lm.x * w), int(lm.y * h)))
        for start_idx, end_idx in HAND_CONNECTIONS:
            cv2.line(frame, points[start_idx], points[end_idx], (0, 180, 255), 2)
        for point in points:
            cv2.circle(frame, point, 4, (255, 255, 255), -1)
        return points

    def _handle_left_click(self, is_click: bool, now: float) -> None:
        if is_click:
            if not self.left_click_active:
                self.left_click_active = True
                self.left_click_started_at = now
            return

        if self.left_click_active:
            duration = now - self.left_click_started_at
            self.left_click_active = False
            if duration <= 0.6:
                if self.left_click_pending and (now - self.left_click_pending_at) <= self.config.tap_window_s:
                    self._double_click()
                    self.left_click_pending = False
                else:
                    self.left_click_pending = True
                    self.left_click_pending_at = now

        if self.left_click_pending and (now - self.left_click_pending_at) > self.config.tap_window_s:
            self._click()
            self.left_click_pending = False

    def _handle_open_hand(self, is_open: bool, now: float) -> None:
        if is_open:
            if not self.open_hand_active:
                self.open_hand_active = True
                self.open_hand_started_at = now
            return

        if self.open_hand_active:
            duration = now - self.open_hand_started_at
            self.open_hand_active = False
            if duration <= 0.8:
                if self.open_hand_pending and (now - self.open_hand_pending_at) <= self.config.open_hand_window_s:
                    self._show_desktop()
                    self.open_hand_pending = False
                else:
                    self.open_hand_pending = True
                    self.open_hand_pending_at = now

        if self.open_hand_pending and (now - self.open_hand_pending_at) > self.config.open_hand_window_s:
            self.open_hand_pending = False

    def _handle_swipe_left(self, is_open_hand: bool, center: tuple[int, int], now: float) -> None:
        if not is_open_hand:
            self.swipe_points.clear()
            self.swipe_active = False
            return

        self.swipe_points.append((now, center[0]))
        while self.swipe_points and (now - self.swipe_points[0][0]) > self.config.swipe_window_s:
            self.swipe_points.popleft()

        if len(self.swipe_points) < 3:
            return

        delta_x = self.swipe_points[-1][1] - self.swipe_points[0][1]
        if delta_x > -self.config.swipe_threshold_px:
            return

        if self.history.can_fire("previous_page", 0.7):
            self._previous_page()
            self.swipe_points.clear()

    def process_frame(self, frame: np.ndarray, timestamp_ms: int) -> np.ndarray:
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.hand_landmarker.detect_for_video(mp_image, timestamp_ms)

        overlay = frame.copy()
        hud_lines = ["AirTouch running"]

        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            handedness = result.handedness[0][0].category_name if result.handedness else "Unknown"
            h, w, _ = frame.shape
            landmark_map = {idx: (int(lm.x * w), int(lm.y * h)) for idx, lm in enumerate(landmarks)}

            fingers = finger_states(landmark_map, handedness)
            pinch = pinch_strength(landmark_map)
            gesture = classify_gesture(fingers, pinch)
            center = palm_center(landmark_map)
            thumb_index_distance = self._distance(landmark_map[4], landmark_map[8])
            now = time.time()

            self.last_snapshot = GestureSnapshot(
                gesture=gesture,
                fingers_up=fingers,
                pinch_strength=pinch,
                center=center,
                landmarks=landmark_map,
            )
            self.history.recent_states.append((gesture, time.time()))
            self.history.recent_states = self.history.recent_states[-12:]

            self._draw_landmarks(overlay, landmarks)

            if gesture == GestureType.OPEN_HAND:
                self.last_open_time = now
                self.last_scroll_y = None
                self.draw_points.clear()
                self._handle_left_click(False, now)
                self._handle_open_hand(True, now)
                self._handle_swipe_left(True, center, now)

            elif gesture == GestureType.FIST:
                self._handle_left_click(False, now)
                self._handle_open_hand(False, now)
                if self.last_open_time and now - self.last_open_time <= self.config.back_window_s:
                    if self.history.can_fire("back", 1.0):
                        self._back()
                self.last_scroll_y = None
                self.draw_points.clear()

            elif gesture == GestureType.LEFT_CLICK:
                self._handle_open_hand(False, now)
                self._handle_left_click(True, now)

            elif gesture == GestureType.INDEX_ONLY:
                self._handle_open_hand(False, now)
                self._handle_left_click(False, now)
                x = int((landmark_map[8][0] / max(w, 1)) * self.screen_w)
                y = int((landmark_map[8][1] / max(h, 1)) * self.screen_h)
                self._move_cursor(x, y)
                self.draw_points.append(landmark_map[8])
                if len(self.draw_points) > 1:
                    for i in range(1, len(self.draw_points)):
                        cv2.line(overlay, self.draw_points[i - 1], self.draw_points[i], (0, 255, 255), 3)
                if self._gesture_is_stable(gesture, 2.0):
                    hud_lines.append("Drawing mode active")

            elif gesture == GestureType.TWO_FINGERS:
                self._handle_open_hand(False, now)
                self._handle_left_click(False, now)
                if self.last_scroll_y is None:
                    self.last_scroll_y = center[1]
                else:
                    delta = center[1] - self.last_scroll_y
                    self.last_scroll_y = center[1]
                    if abs(delta) >= 12 and self.history.can_fire("scroll", 0.08):
                        self._scroll(-1 if delta > 0 else 1)
                self.draw_points.clear()

            elif gesture == GestureType.THREE_FINGERS:
                self._handle_open_hand(False, now)
                self._handle_left_click(False, now)
                if self._gesture_is_stable(gesture, 0.25) and self.history.can_fire("alt_tab", 1.0):
                    self._alt_tab()
                self.draw_points.clear()

            else:
                self._handle_open_hand(False, now)
                self._handle_left_click(False, now)
                self.draw_points.clear()

            cv2.circle(overlay, landmark_map[8], 10, (255, 0, 0), -1)
            cv2.circle(overlay, center, 10, (0, 255, 0), -1)
            hud_lines.extend(
                [
                    f"Gesture: {gesture.value}",
                    f"Handedness: {handedness}",
                    f"Fingers: {fingers}",
                    f"Thumb-Index: {int(thumb_index_distance)}px",
                    "Double click = pinch twice quickly",
                    "Open hand twice = show desktop",
                    "Swipe left = previous page",
                ]
            )
        else:
            self.last_snapshot = None
            self.draw_points.clear()
            self.last_scroll_y = None
            hud_lines.append("No hand detected")
            self._handle_left_click(False, time.time())
            self._handle_open_hand(False, time.time())

        blended = cv2.addWeighted(overlay, 0.72, frame, 0.28, 0)
        self._draw_hud(blended, hud_lines)
        return blended

    def _draw_hud(self, frame: np.ndarray, hud_lines: list[str]) -> None:
        cv2.rectangle(frame, (10, 10), (1238, 320), (18, 18, 18), -1)
        cv2.rectangle(frame, (10, 10), (1238, 320), (0, 200, 255), 2)
        cv2.putText(
            frame,
            "AirTouch Controller",
            (24, 42),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.95,
            (0, 240, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Keep gestures steady for 0.2 to 0.35 seconds",
            (24, 68),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            (180, 220, 255),
            1,
            cv2.LINE_AA,
        )

        self._draw_text_column(
            frame,
            "Mouse Commands",
            [
                "Move cursor: point index finger",
                "Left click: thumb touches index",
                "Double click: pinch twice quickly",
                "Scroll: index + middle up",
            ],
            24,
            104,
        )
        self._draw_text_column(
            frame,
            "System Commands",
            [
                "Back: open hand then fist",
                "Show desktop: open hand twice",
                "Alt + Tab: three fingers up",
                "Previous page: swipe left",
            ],
            415,
            104,
        )
        self._draw_text_column(
            frame,
            "Finger Guide",
            [
                "Open hand = idle / reset",
                "Fist = stop and back trigger",
                "Index only = move cursor",
                "Index + middle = scroll mode",
            ],
            800,
            104,
        )

        if hud_lines:
            cv2.putText(
                frame,
                hud_lines[0],
                (24, 318),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.56,
                (180, 220, 255),
                2,
                cv2.LINE_AA,
            )

    def _draw_text_column(self, frame: np.ndarray, title: str, lines: list[str], x: int, y: int) -> None:
        cv2.putText(
            frame,
            title,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.70,
            (0, 200, 255),
            2,
            cv2.LINE_AA,
        )
        for index, text in enumerate(lines, start=1):
            cv2.putText(
                frame,
                text,
                (x, y + index * 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.54,
                (235, 235, 235),
                1,
                cv2.LINE_AA,
            )


def run_app() -> None:
    app = AirTouchApp()
    capture = cv2.VideoCapture(app.config.camera_index)
    if not capture.isOpened():
        raise RuntimeError("Could not open webcam. Check camera permissions and index.")

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            frame = cv2.resize(frame, (1280, 720))
            output = app.process_frame(frame, int(time.time() * 1000))
            cv2.imshow("AirTouch", output)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        capture.release()
        cv2.destroyAllWindows()
        app.hand_landmarker.close()
