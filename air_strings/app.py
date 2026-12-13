"""Wiring only: capture, track, apply gestures, play, draw."""
from __future__ import annotations

import time

import cv2

from .audio.synth import Synth, pluck_wave
from .config import Config
from .filters.background import BackgroundFilter
from .gestures.base import Gesture
from .gestures.pin import PinGesture
from .instrument.instrument import Instrument
from .render.overlay import draw
from .tracking.mediapipe_tracker import MediaPipeTracker
from .gestures.pitch import PitchKnobGesture
from .render.knobs import draw_knobs

WINDOW = "Air Strings"


def run(config: Config = Config(), background_path: str | None = None) -> None:
    camera = cv2.VideoCapture(config.camera_index)
    if not camera.isOpened():
        raise SystemExit("Could not open the camera. Check permissions or camera_index.")
    tracker = MediaPipeTracker()
    synth = Synth()
    background = BackgroundFilter(background_path)
    instrument = Instrument(config)
    gestures: list[Gesture] = [PinGesture(config), PitchKnobGesture(config)]

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            now = time.monotonic()
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            timestamp_ms = int(now * 1000)
            hands = tracker.detect(rgb, timestamp_ms)
            frame = background.apply(frame, rgb, timestamp_ms)

            for gesture in gestures:
                gesture.update(hands, instrument, frame.shape[1], now)
            for s in instrument.strings:
                pluck_wave(round(s.frequency))  # pre-compute, cached
            for s in instrument.update(hands, now):
                synth.play(s.frequency)

            draw(frame, hands, instrument.strings, now)
            draw_knobs(frame, instrument)
            cv2.imshow(WINDOW, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("b"):
                background.toggle("blur")
            if key == ord("i"):
                background.toggle("custom")
            if key == ord("c"):
                instrument.clear()
    finally:
        camera.release()
        synth.close()
        tracker.close()
        background.close()
        cv2.destroyAllWindows()
