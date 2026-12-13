"""Shared data shapes. Every module talks through these."""
from dataclasses import dataclass
from dataclasses import dataclass, field

Point = tuple[float, float]
FINGERTIPS = (4, 8, 12, 16, 20)


@dataclass(frozen=True)
class Hand:
    id: str
    points: list[Point]  # 21 landmarks in screen pixels


@dataclass
class VirtualString:
    a: Point
    b: Point
    frequency: float
    created_at: float
    plucked_at: float = float("-inf")
    knob: float = 0.0
    base_frequency: float = field(init=False)

    def __post_init__(self) -> None:
        self.base_frequency = self.frequency

    @property
    def left_end(self) -> Point:
        return min(self.a, self.b)

    @property
    def right_end(self) -> Point:
        return max(self.a, self.b)