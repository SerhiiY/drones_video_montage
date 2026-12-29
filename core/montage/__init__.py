"""Модуль фінальної збірки монтажу."""

from core.montage.encoders import encode_bumper_with_audio, encode_clip_silent
from core.montage.pipeline import run_montage_job

__all__ = [
    "encode_bumper_with_audio",
    "encode_clip_silent",
    "run_montage_job",
]
