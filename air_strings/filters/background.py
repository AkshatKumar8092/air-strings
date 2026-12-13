"""Teams-style background: blur or a custom image."""
import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

from ..core.models import ensure_model

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
             "selfie_segmenter/float16/latest/selfie_segmenter.tflite")


class BackgroundFilter:
    def __init__(self, image_path: str | None = None) -> None:
        self.mode: str | None = None  # None, "blur" or "custom"
        self._image = cv2.imread(image_path) if image_path else None
        if image_path and self._image is None:
            raise SystemExit(f"Could not read background image: {image_path}")
        options = vision.ImageSegmenterOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=ensure_model(MODEL_URL)),
            running_mode=vision.RunningMode.VIDEO,
            output_confidence_masks=True,
        )
        self._segmenter = vision.ImageSegmenter.create_from_options(options)

    def toggle(self, mode: str) -> None:
        if mode == "custom" and self._image is None:
            print("No custom image. Start with: python main.py --background photo.jpg")
            return
        self.mode = None if self.mode == mode else mode

    def apply(self, frame, rgb_frame, timestamp_ms: int):
        if self.mode is None:
            return frame
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        result = self._segmenter.segment_for_video(image, timestamp_ms)
        mask = np.squeeze(result.confidence_masks[0].numpy_view())
        mask = cv2.GaussianBlur(mask, (7, 7), 0)[..., None]  # soften edges
        if self.mode == "blur":
            background = cv2.GaussianBlur(frame, (55, 55), 0)
        else:
            background = cv2.resize(self._image, (frame.shape[1], frame.shape[0]))
        return (frame * mask + background * (1 - mask)).astype(np.uint8)

    def close(self) -> None:
        self._segmenter.close()
