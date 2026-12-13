import cv2

from ..instrument.instrument import Instrument


def draw_knobs(frame, instrument: Instrument) -> None:
    for s in instrument.strings:
        x, y = map(int, s.left_end)
        cv2.circle(frame, (x, y), 18, (0, 0, 255), -1)
        if s is instrument.selected:
            cv2.circle(frame, (x, y), 25, (255, 255, 255), 2)
        if s is instrument.hovered:
            cv2.rectangle(frame, (x - 30, y - 30), (x + 30, y - 22), (255, 255, 255), 1)
            end = x - 30 + int(60 * instrument.hover_progress)
            cv2.rectangle(frame, (x - 30, y - 30), (end, y - 22), (0, 255, 0), -1)
        rx, ry = map(int, s.right_end)
        label = f"{s.knob:+.1f} ({s.frequency:.0f} Hz)"
        cv2.putText(frame, label, (rx + 12, ry), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (255, 255, 255), 2)