from math import dist

from ..config import Config
from ..core.types import Hand, VirtualString
from ..instrument.instrument import Instrument


def thumb_direction(hand: Hand) -> int:
    """+1 for thumbs-up, -1 for thumbs-down, 0 otherwise."""
    p = hand.points
    if any(dist(p[t], p[0]) > dist(p[t - 2], p[0]) for t in (8, 12, 16, 20)):
        return 0
    dx, dy = p[4][0] - p[2][0], p[4][1] - p[2][1]
    if abs(dy) < abs(dx) or abs(dy) < 0.4 * dist(p[0], p[9]):
        return 0
    return 1 if dy < 0 else -1


class PitchKnobGesture:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._hover_since = 0.0
        self._thumb = 0
        self._thumb_since = 0.0

    def update(self, hands: list[Hand], instrument: Instrument,
               frame_width: int, now: float) -> None:
        hand = next((h for h in hands if h.id == self.config.left_hand_label), None)
        direction = thumb_direction(hand) if hand else 0
        target = self._dot_under(hand, instrument) if hand and not direction else None
        instrument.muted_hands = {hand.id} if hand and (direction or target) else set()
        self._select(target, instrument, now)
        self._adjust(direction, instrument, now)

    def _dot_under(self, hand: Hand, instrument: Instrument) -> VirtualString | None:
        near = [(dist(hand.points[8], s.left_end), i, s)
                for i, s in enumerate(instrument.strings)]
        best = min(near, default=None)
        return best[2] if best and best[0] <= self.config.dot_radius_px else None

    def _select(self, target, instrument: Instrument, now: float) -> None:
        if target is not instrument.hovered:
            instrument.hovered, self._hover_since = target, now
        progress = (now - self._hover_since) / self.config.dwell_seconds
        instrument.hover_progress = min(progress, 1.0) if target else 0.0
        if target and progress >= 1:
            instrument.selected = target

    def _adjust(self, direction: int, instrument: Instrument, now: float) -> None:
        if direction != self._thumb:
            self._thumb, self._thumb_since = direction, now
        elif (direction and instrument.selected in instrument.strings
              and now - self._thumb_since >= self.config.knob_repeat_seconds):
            instrument.turn_knob(instrument.selected, direction, now)
            self._thumb_since = now