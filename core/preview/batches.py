"""Розподіл кліпів по пачках і кодування одного прев'ю-фрагмента."""

import threading
from pathlib import Path

from core.config import PREVIEW_CRF, PREVIEW_FPS, PREVIEW_H, PREVIEW_PRESET, PREVIEW_W
from core.ffmpeg_text import escape_drawtext
from core.ffmpeg_utils import get_duration, run_ffmpeg


def split_into_batches(
    clips: list, num_batches: int, interleave: bool = True
) -> list[list]:
    """Розподіляє кліпи по пачках (через один або підряд за алфавітом)."""
    if interleave and num_batches > 1:
        return [clips[idx::num_batches] for idx in range(num_batches)]

    batches: list[list] = []
    base_size, remainder = divmod(len(clips), num_batches)
    start = 0
    for idx in range(num_batches):
        size = base_size + (1 if idx < remainder else 0)
        batches.append(clips[start : start + size])
        start += size
    return batches


def format_preview_rel_name(
    clip: Path,
    root_d: Path,
    dirs: list[Path],
    recursive: bool,
    unique_dir_names: bool,
) -> str:
    if len(dirs) <= 1:
        return clip.relative_to(root_d).as_posix() if recursive else clip.name
    if unique_dir_names:
        return f"{root_d.name}/{clip.relative_to(root_d).as_posix()}"
    return clip.resolve().as_posix()


def encode_preview_clip(
    clip: Path,
    part_out: Path,
    rel_name: str,
    font_opt: str,
    trim_end: float,
    cancel_event: threading.Event | None = None,
) -> tuple[bool, float]:
    """Кодує один кліп у формат прев'ю. Повертає (encoded_ok, clip_dur)."""
    trim_args: list[str] = []
    clip_dur = 0.0
    if trim_end > 0:
        clip_dur = get_duration(clip)
        target_dur = clip_dur - trim_end
        if target_dur <= 0.05:
            return False, clip_dur
        trim_args = ["-t", f"{target_dur:.3f}"]

    label = escape_drawtext(rel_name)
    vf = (
        f"scale={PREVIEW_W}:{PREVIEW_H}:force_original_aspect_ratio=decrease,"
        f"pad={PREVIEW_W}:{PREVIEW_H}:(ow-iw)/2:(oh-ih)/2:black,"
        f"fps={PREVIEW_FPS},"
        f"drawtext={font_opt}text='{label} | %{{pts\\:hms}}':"
        f"x=12:y=12:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.65:boxborderw=5"
    )
    run_ffmpeg(
        [
            "-i", str(clip),
            *trim_args,
            "-vf", vf,
            "-an",
            "-c:v", "libx264",
            "-preset", PREVIEW_PRESET,
            "-crf", PREVIEW_CRF,
            "-pix_fmt", "yuv420p",
            str(part_out),
        ],
        cancel_event=cancel_event,
    )
    return True, clip_dur
