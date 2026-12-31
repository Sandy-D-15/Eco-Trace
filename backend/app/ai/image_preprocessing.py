"""Shared image preprocessing for waste-model training and inference."""
import numpy as np
from PIL import Image

IMAGE_SIZE = (224, 224)


def preprocess_image(image):
    """Convert a PIL image to MobileNetV2's expected [-1, 1] RGB float array."""
    resized = image.convert("RGB").resize(IMAGE_SIZE)
    pixels = np.asarray(resized, dtype=np.float32)
    return (pixels / 127.5) - 1.0
