"""Модуль генерації прев'ю-відео."""

from core.preview.batches import split_into_batches
from core.preview.pipeline import run_preview_job

__all__ = ["run_preview_job", "split_into_batches"]
