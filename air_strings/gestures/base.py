from typing import Protocol

from ..core.types import Hand
from ..instrument.instrument import Instrument


class Gesture(Protocol):
    def update(self, hands: list[Hand], instrument: Instrument,
               frame_width: int, now: float) -> None: ...
