from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from collections import deque
from typing import Iterable
import math
import time


class GestureType(str, Enum):
    IDLE = "idle"
    OPEN_HAND = "open_hand"
    FIST = "fist"
    LEFT_CLICK = "left_click"
    INDEX_ONLY = "index_only"
    TWO_FINGERS = "two_fingers"
    THREE_FINGERS = "three_fingers"


@dataclass
class GestureSnapshot:
    gesture: GestureType
    fingers_up: list[bool]
    pinch_strength: float = 0.0
    center: tuple[int, int] = (0, 0)
    landmarks: dict[int, tuple[int, int]] = field(default_factory=dict)


@dataclass
class GestureHistory:
    recent_states: list[tuple[GestureType, float]] = field(default_factory=list)
    swipe_points: deque[tuple[float, float]] = field(default_factory=deque)
    scroll_points: deque[tuple[float, float]] = field(default_factory=deque)
    last_action_time: dict[str, float] = field(default_factory=dict)
    back_cycle_count: int = 0
    last_back_state: GestureType | None = None
    back_window_started: float = 0.0

    def can_fire(self, key: str, cooldown: float) -> bool:
        now = time.time()
        last = self.last_action_time.get(key, 0.0)
        if now - last < cooldown:
            return False
        self.last_action_time[key] = now
        return True


def finger_states(
    landmarks: dict[int, tuple[int, int]],
    handedness: str | None,
) -> list[bool]:
    """
    Returns [thumb, index, middle, ring, pinky] finger-up states.
    """
    thumb_tip = landmarks[4]
    thumb_ip = landmarks[3]
    index_tip = landmarks[8]
    index_pip = landmarks[6]
    middle_tip = landmarks[12]
    middle_pip = landmarks[10]
    ring_tip = landmarks[16]
    ring_pip = landmarks[14]
    pinky_tip = landmarks[20]
    pinky_pip = landmarks[18]

    thumb_up = False
    if handedness == "Right":
        thumb_up = thumb_tip[0] < thumb_ip[0]
    elif handedness == "Left":
        thumb_up = thumb_tip[0] > thumb_ip[0]
    else:
        thumb_up = abs(thumb_tip[0] - thumb_ip[0]) > 15

    return [
        thumb_up,
        index_tip[1] < index_pip[1],
        middle_tip[1] < middle_pip[1],
        ring_tip[1] < ring_pip[1],
        pinky_tip[1] < pinky_pip[1],
    ]


def classify_gesture(fingers_up: Iterable[bool], pinch_strength: float) -> GestureType:
    thumb, index, middle, ring, pinky = list(fingers_up)
    up_count = sum(1 for value in [thumb, index, middle, ring, pinky] if value)

    if up_count == 0:
        return GestureType.FIST
    if up_count == 5:
        return GestureType.OPEN_HAND
    if thumb and index and not middle and not ring and not pinky and pinch_strength < 0.28:
        return GestureType.LEFT_CLICK
    if index and middle and not ring and not pinky:
        return GestureType.TWO_FINGERS
    if index and middle and ring and not pinky:
        return GestureType.THREE_FINGERS
    if index and not middle and not ring and not pinky:
        return GestureType.INDEX_ONLY
    return GestureType.IDLE


def dist(a: tuple[int, int], b: tuple[int, int]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pinch_strength(landmarks: dict[int, tuple[int, int]]) -> float:
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    wrist = landmarks[0]
    index_mcp = landmarks[5]
    pinky_mcp = landmarks[17]
    hand_scale = max(dist(index_mcp, pinky_mcp), dist(wrist, index_mcp), 1.0)
    return dist(thumb_tip, index_tip) / hand_scale


def palm_center(landmarks: dict[int, tuple[int, int]]) -> tuple[int, int]:
    points = [landmarks[i] for i in [0, 5, 9, 13, 17]]
    x = int(sum(point[0] for point in points) / len(points))
    y = int(sum(point[1] for point in points) / len(points))
    return x, y
