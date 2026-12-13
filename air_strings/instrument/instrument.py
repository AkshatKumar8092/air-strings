from math import dist

from ..config import Config
from ..core.geometry import segments_cross
from ..core.types import FINGERTIPS, Hand, Point, VirtualString


class Instrument:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.strings: list[VirtualString] = []
        self._previous: dict[tuple[str, int], Point] = {}

    def add_string(self, a: Point, b: Point, frame_width: int, now: float) -> None:
        length = dist(a, b)
        if length < self.config.min_length_px:
            return
        frequency = min(880.0, max(82.0, 110.0 * frame_width / length))
        self.strings.append(VirtualString(a, b, frequency, now))
        del self.strings[:-self.config.max_strings]

    def clear(self) -> None:
        self.strings.clear()

    def update(self, hands: list[Hand], now: float) -> list[VirtualString]:
        """Return the strings plucked during this frame."""
        current = {(h.id, tip): h.points[tip] for h in hands for tip in FINGERTIPS}
        plucked = []
        for key, end in current.items():
            start = self._previous.get(key)
            if start is None:
                continue
            for s in self.strings:
                ready = (now - s.created_at > self.config.arm_delay
                         and now - s.plucked_at > self.config.pluck_cooldown)
                if ready and segments_cross(start, end, s.a, s.b):
                    s.plucked_at = now
                    plucked.append(s)
        self._previous = current
        return plucked
