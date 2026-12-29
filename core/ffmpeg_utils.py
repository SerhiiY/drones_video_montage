"""Базові функції для запуску FFmpeg / FFprobe та списків concat."""

import os
import subprocess
import threading
from pathlib import Path

_SUBPROCESS_FLAGS = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


class CancelledError(Exception):
    """Виняток при скасуванні задачі користувачем."""


def run_ffmpeg(
    args: list[str], cancel_event: threading.Event | None = None
) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    proc = subprocess.Popen(cmd, creationflags=_SUBPROCESS_FLAGS)
    while proc.poll() is None:
        if cancel_event is not None and cancel_event.is_set():
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
            raise CancelledError("Операцію скасовано користувачем.")
        try:
            proc.wait(timeout=0.2)
        except subprocess.TimeoutExpired:
            pass
    if proc.returncode != 0:
        raise RuntimeError(f"Помилка FFmpeg під час виконання: {' '.join(cmd)}")


def write_concat_list(files: list[Path], list_path: Path) -> None:
    with open(list_path, "w", encoding="utf-8") as f:
        for p in files:
            safe_path = p.resolve().as_posix().replace("'", r"'\''")
            f.write(f"file '{safe_path}'\n")


def get_duration(file_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path),
    ]
    out = subprocess.check_output(
        cmd, text=True, creationflags=_SUBPROCESS_FLAGS
    ).strip()
    return float(out)


def has_audio_stream(file_path: Path) -> bool:
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "a",
        "-show_entries", "stream=codec_type",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path),
    ]
    out = subprocess.check_output(
        cmd, text=True, creationflags=_SUBPROCESS_FLAGS
    ).strip()
    return bool(out)
