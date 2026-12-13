from math import dist, exp, sin

import cv2
import numpy as np

from ..core.types import FINGERTIPS, Hand, VirtualString


def draw(frame, hands: list[Hand], strings: list[VirtualString], now: float) -> None:
    for s in strings:
        age = now - s.plucked_at
        wobble = 18 * exp(-age / 0.3) * sin(age * 80) if age < 2 else 0.0
        length = dist(s.a, s.b)
        t = np.linspace(0, 1, 30)[:, None]
        normal = np.array([s.a[1] - s.b[1], s.b[0] - s.a[0]]) / length
        line = np.array(s.a) * (1 - t) + np.array(s.b) * t + normal * wobble * np.sin(np.pi * t)
        cv2.polylines(frame, [line.astype(np.int32)], False, (102, 209, 255), 3, cv2.LINE_AA)
    for hand in hands:
        for tip in FINGERTIPS:
            x, y = hand.points[tip]
            cv2.circle(frame, (int(x), int(y)), 7, (240, 201, 76), -1)
    cv2.putText(frame, "B blur | I custom background | C clear | Q quit",
                (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
