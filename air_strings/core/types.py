"""Shared data shapes. Every module talks through these."""
from dataclasses import dataclass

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
