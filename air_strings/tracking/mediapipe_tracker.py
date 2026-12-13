"""The only file that knows about MediaPipe."""
import urllib.request
from pathlib import Path

import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

from ..core.types import Hand

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
MODEL_PATH = Path("hand_landmarker.task")


class MediaPipeTracker:
    def __init__(self) -> None:
        if not MODEL_PATH.exists():
            partial = MODEL_PATH.with_suffix(".part")
            urllib.request.urlretrieve(MODEL_URL, partial)
            partial.rename(MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)

    def detect(self, rgb_frame, timestamp_ms: int) -> list[Hand]:
        height, width = rgb_frame.shape[:2]
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        result = self._landmarker.detect_for_video(image, timestamp_ms)
        return [
            Hand(sides[0].category_name, [(p.x * width, p.y * height) for p in marks])
            for marks, sides in zip(result.hand_landmarks, result.handedness)
        ]

    def close(self) -> None:
        self._landmarker.close()
