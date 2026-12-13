from math import dist

from ..config import Config
from ..core.geometry import segments_cross
from ..core.types import FINGERTIPS, Hand, Point, VirtualString


class Instrument:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.strings: list[VirtualString] = []
        self._previous: dict[tuple[str, int], Point] = {}
        self.selected: VirtualString | None = None
        self.hovered: VirtualString | None = None
        self.hover_progress = 0.0
        self.muted_hands: set[str] = set()
        self._pending: list[VirtualString] = []

    def add_string(self, a: Point, b: Point, frame_width: int, now: float) -> None:
        length = dist(a, b)
        if length < self.config.min_length_px:
            return
        frequency = min(880.0, max(82.0, 110.0 * frame_width / length))
        self.strings.append(VirtualString(a, b, frequency, now))
        del self.strings[:-self.config.max_strings]

    def clear(self) -> None:
        self.strings.clear()
        self._pending.clear()
        self.selected = self.hovered = None

    def turn_knob(self, s: VirtualString, direction: int, now: float) -> None:
        c = self.config
        knob = max(-c.knob_limit, min(c.knob_limit, s.knob + direction * c.knob_step))
        if knob == s.knob:
            return
        s.knob = knob
        hz = s.base_frequency * 2 ** (knob / c.knob_per_semitone / 12)
        s.frequency = max(c.knob_min_hz, min(c.knob_max_hz, hz))
        s.plucked_at = now
        self._pending.append(s)

    def update(self, hands: list[Hand], now: float) -> list[VirtualString]:
        """Return the strings plucked during this frame."""
        current = {(h.id, tip): h.points[tip] for h in hands
                   if h.id not in self.muted_hands for tip in FINGERTIPS}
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
        plucked += self._pending
        self._pending.clear()
        return plucked
