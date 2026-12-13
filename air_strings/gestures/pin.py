from math import dist

from ..config import Config
from ..core.types import Hand, Point
from ..instrument.instrument import Instrument


def is_pointing(hand: Hand) -> bool:
    """Index finger extended, the other three curled."""
    p = hand.points

    def extended(tip: int) -> bool:
        return dist(p[tip], p[0]) > dist(p[tip - 2], p[0])

    return extended(8) and not any(extended(t) for t in (12, 16, 20))


class PinGesture:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._reset()

    def _reset(self) -> None:
        self._anchor: list[Point] | None = None
        self._since = 0.0
        self._fired = False

    def update(self, hands: list[Hand], instrument: Instrument,
               frame_width: int, now: float) -> None:
        if len(hands) != 2 or not all(map(is_pointing, hands)):
            self._reset()
            return
        tips = [h.points[8] for h in hands]
        still = self._anchor is not None and all(
            any(dist(t, a) < self.config.hold_tolerance_px for a in self._anchor)
            for t in tips)
        if not still:
            self._anchor, self._since = tips, now
        elif not self._fired and now - self._since >= self.config.hold_seconds:
            instrument.add_string(tips[0], tips[1], frame_width, now)
            self._fired = True
