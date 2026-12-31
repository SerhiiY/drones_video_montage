"""Кодування окремих кліпів (без звуку) та заставок інтро/аутро (зі звуком)."""

import threading
from collections.abc import Sequence
from pathlib import Path

from core.config import (
    AUDIO_BITRATE, AUDIO_CHANNELS, AUDIO_RATE,
    DEFAULT_BLUR_PRESET, DEFAULT_BLUR_STRENGTH,
    DEFAULT_LOGO_OPACITY, DEFAULT_LOGO_SCALE, DEFAULT_LOGO_X, DEFAULT_LOGO_Y,
    VIDEO_CRF, VIDEO_PRESET, VIDEO_TIMESCALE,
)
from core.ffmpeg_text import escape_drawtext, find_font_filter
from core.ffmpeg_utils import has_audio_stream, run_ffmpeg
from core.filters import (
    LogoOverlay,
    base_video_filter,
    build_clip_filter_complex,
    normalize_logos,
    resolve_blur_preset,
)

_VIDEO_CODEC = [
    "-c:v", "libx264", "-preset", VIDEO_PRESET, "-crf", VIDEO_CRF,
    "-pix_fmt", "yuv420p", "-video_track_timescale", VIDEO_TIMESCALE,
]
_AUDIO_CODEC = ["-c:a", "aac", "-ar", AUDIO_RATE, "-ac", AUDIO_CHANNELS, "-b:a", AUDIO_BITRATE]


def encode_clip_silent(
    src: Path,
    dst: Path,
    start_sec: float,
    duration: float,
    label: str | None = None,
    blur_preset: str = DEFAULT_BLUR_PRESET,
    blur_strength: int = DEFAULT_BLUR_STRENGTH,
    logos: Sequence[LogoOverlay] | None = None,
    logo_file: Path | None = None,
    logo_x: float = DEFAULT_LOGO_X,
    logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE,
    logo_opacity: float = DEFAULT_LOGO_OPACITY,
    cancel_event: threading.Event | None = None,
) -> None:
    """Точна покадрова обрізка (-ss після -i не збивається на ключових кадрах)."""
    effective_blur = resolve_blur_preset(blur_preset, filename=src.name)
    active_logos = normalize_logos(
        logos=logos,
        logo_file=logo_file,
        logo_x=logo_x,
        logo_y=logo_y,
        logo_scale=logo_scale,
        logo_opacity=logo_opacity,
    )
    fc = build_clip_filter_complex(
        blur_preset=effective_blur,
        blur_strength=blur_strength,
        logos=active_logos,
        label=label,
    )
    input_args = ["-i", str(src)]
    for lg in active_logos:
        input_args.extend(["-i", str(lg.file)])

    if fc is not None:
        filter_args = ["-filter_complex", fc, "-map", "[vout]"]
    else:
        vf = base_video_filter()
        if label:
            vf += (
                f",drawtext={find_font_filter()}text='{escape_drawtext(label)}':"
                f"x=12:y=12:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.65:boxborderw=6"
            )
        filter_args = ["-vf", vf]

    run_ffmpeg(
        [
            *input_args,
            "-ss", f"{start_sec:.3f}", "-t", f"{duration:.3f}",
            *filter_args, "-an", *_VIDEO_CODEC, str(dst),
        ],
        cancel_event=cancel_event,
    )


def encode_bumper_with_audio(
    src: Path,
    dst: Path,
    start_sec: float,
    duration: float,
    cancel_event: threading.Event | None = None,
) -> None:
    """Кодує інтро/аутро з покадровою точністю та нормалізацією рідного звуку."""
    if has_audio_stream(src):
        args = [
            "-i", str(src), "-ss", f"{start_sec:.3f}", "-t", f"{duration:.3f}",
            "-vf", base_video_filter(), "-af", "apad",
            *_VIDEO_CODEC, *_AUDIO_CODEC, str(dst),
        ]
    else:
        args = [
            "-i", str(src), "-f", "lavfi", "-i", f"anullsrc=r={AUDIO_RATE}:cl=stereo",
            "-map", "0:v:0", "-map", "1:a:0",
            "-ss", f"{start_sec:.3f}", "-t", f"{duration:.3f}",
            "-vf", base_video_filter(), *_VIDEO_CODEC, *_AUDIO_CODEC, str(dst),
        ]
    run_ffmpeg(args, cancel_event=cancel_event)
