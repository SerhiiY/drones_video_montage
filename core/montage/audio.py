"""Склейка відеосегментів і накладання музичної доріжки на блок кліпів."""

import threading
from collections.abc import Callable
from pathlib import Path

from core.config import (
    AUDIO_BITRATE,
    AUDIO_CHANNELS,
    AUDIO_RATE,
    MUSIC_FADE_IN,
    MUSIC_FADE_OUT,
)
from core.ffmpeg_utils import get_duration, run_ffmpeg, write_concat_list


def concat_segments(
    segments: list[Path],
    list_path: Path,
    dst: Path,
    faststart: bool = False,
    cancel_event: threading.Event | None = None,
) -> None:
    write_concat_list(segments, list_path)
    extra = ["-movflags", "+faststart"] if faststart else []
    run_ffmpeg(
        ["-f", "concat", "-safe", "0", "-i", str(list_path), "-c", "copy", *extra, str(dst)],
        cancel_event=cancel_event,
    )


def attach_music_to_clips(
    clips_silent: Path,
    dst: Path,
    music_file: Path | None,
    music_start: float,
    music_volume: float,
    log: Callable[[str], None] = print,
    cancel_event: threading.Event | None = None,
) -> None:
    """Накладає трек (із фейдами та зацикленням при потребі) або тишу на блок кліпів."""
    clips_dur = get_duration(clips_silent)
    audio_codec = [
        "-c:a", "aac", "-ar", AUDIO_RATE, "-ac", AUDIO_CHANNELS, "-b:a", AUDIO_BITRATE
    ]

    if music_file is None:
        log("  Музику не обрано — блок кліпів буде з тишею.")
        run_ffmpeg(
            [
                "-i", str(clips_silent),
                "-f", "lavfi", "-i", f"anullsrc=r={AUDIO_RATE}:cl=stereo",
                "-map", "0:v:0", "-map", "1:a:0",
                "-t", f"{clips_dur:.3f}",
                "-c:v", "copy",
                *audio_codec,
                str(dst),
            ],
            cancel_event=cancel_event,
        )
        return

    music_dur = get_duration(music_file)
    fade_out_start = max(0.0, clips_dur - MUSIC_FADE_OUT)
    af = (
        f"volume={music_volume},"
        f"afade=t=in:st=0:d={MUSIC_FADE_IN},"
        f"afade=t=out:st={fade_out_start:.2f}:d={MUSIC_FADE_OUT}"
    )
    log(f"  Накладання треку {music_file} на блок кліпів ({clips_dur:.1f} с)...")

    if music_dur - music_start >= clips_dur:
        music_input = ["-ss", str(music_start), "-i", str(music_file)]
    else:
        log("  Увага: трек коротший за блок кліпів — його буде зациклено.")
        music_input = ["-stream_loop", "-1", "-i", str(music_file)]

    run_ffmpeg(
        [
            "-i", str(clips_silent),
            *music_input,
            "-map", "0:v:0", "-map", "1:a:0",
            "-t", f"{clips_dur:.3f}",
            "-c:v", "copy",
            *audio_codec,
            "-af", af,
            str(dst),
        ],
        cancel_event=cancel_event,
    )
