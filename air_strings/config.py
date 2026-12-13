from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    camera_index: int = 0
    hold_seconds: float = 1.0
    hold_tolerance_px: float = 25.0
    arm_delay: float = 0.6
    pluck_cooldown: float = 0.12
    min_length_px: float = 80.0
    max_strings: int = 6
