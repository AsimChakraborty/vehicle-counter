"""YOLO model loading with a process-wide cache."""

from __future__ import annotations

from ultralytics import YOLO

from ..config import DEFAULT_MODEL

_MODEL_CACHE: dict[str, YOLO] = {}


def get_model(model_path: str = DEFAULT_MODEL) -> YOLO:
    if model_path not in _MODEL_CACHE:
        _MODEL_CACHE[model_path] = YOLO(model_path)
    return _MODEL_CACHE[model_path]
