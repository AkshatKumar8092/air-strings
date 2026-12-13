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

    dwell_seconds: float = 3.0          # hold on a red dot to select
    dot_radius_px: float = 100.0         # how close counts as "on the dot"
    knob_repeat_seconds: float = 1.5    # thumb hold time per step
    knob_step: float = 0.5
    knob_limit: float = 10.0            # range is -limit to +limit
    knob_per_semitone: float = 0.5
    knob_min_hz: float = 26.0
    knob_max_hz: float = 2800.0
    left_hand_label: str = "Left"       # use "Right" if your hands come out swapped
