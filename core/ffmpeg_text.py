"""Шрифти drawtext для FFmpeg та витягування кадру для прев'ю логотипу."""

import os
from pathlib import Path

from core.ffmpeg_utils import get_duration, run_ffmpeg


def find_font_filter() -> str:
    candidates = [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for font_path in candidates:
        if os.path.exists(font_path):
            escaped = font_path.replace(":", r"\:")
            return f"fontfile='{escaped}':"
    return ""


def escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "/")
        .replace(":", "-")
        .replace("'", "")
        .replace("%", "%%")
        .replace(";", ",")
    )


def extract_preview_frame(
    video_path: Path,
    dst_path: Path,
    width: int = 800,
    height: int = 450,
) -> bool:
    """Витягує один 16:9 кадр із відео для фону у вікні розміщення логотипу."""
    try:
        dur = get_duration(video_path)
        seek = max(0.0, min(dur * 0.5, max(0.0, dur - 0.5)))
    except Exception:
        seek = 0.0
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1"
    )
    try:
        run_ffmpeg(
            [
                "-ss", f"{seek:.2f}",
                "-i", str(video_path),
                "-frames:v", "1",
                "-vf", vf,
                "-q:v", "3",
                str(dst_path),
            ]
        )
        return dst_path.exists() and dst_path.stat().st_size > 0
    except Exception:
        return False
