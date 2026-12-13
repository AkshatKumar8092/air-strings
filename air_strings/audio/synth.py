"""Karplus-Strong synthesis with a small polyphonic mixer."""
from functools import lru_cache
from threading import Lock

import numpy as np
import sounddevice as sd

RATE = 44100


@lru_cache(maxsize=32)
def pluck_wave(frequency: int, seconds: float = 2.0) -> np.ndarray:
    period = RATE // frequency
    wave = np.empty(int(RATE * seconds), dtype=np.float32)
    wave[:period] = np.random.default_rng().uniform(-1, 1, period)
    for i in range(period, len(wave)):
        wave[i] = 0.498 * (wave[i - period] + wave[i - period + 1])
    return wave


class Synth:
    def __init__(self) -> None:
        self._voices: list[tuple[np.ndarray, int]] = []
        self._lock = Lock()
        self._stream = sd.OutputStream(samplerate=RATE, channels=1,
                                       dtype="float32", callback=self._mix)
        self._stream.start()

    def play(self, frequency: float) -> None:
        wave = pluck_wave(round(frequency))
        with self._lock:
            self._voices.append((wave, 0))

    def _mix(self, out, frames, _time, _status) -> None:
        out.fill(0)
        with self._lock:
            remaining = []
            for wave, pos in self._voices:
                chunk = wave[pos:pos + frames]
                out[:len(chunk), 0] += 0.3 * chunk
                if pos + frames < len(wave):
                    remaining.append((wave, pos + frames))
            self._voices = remaining
        np.clip(out, -1, 1, out=out)

    def close(self) -> None:
        self._stream.close()
