"""Етап 1 монтажу: почергове покадрове кодування кліпів зі списку."""

import threading
from collections.abc import Callable, Sequence
from pathlib import Path

from core.config import (
    BLUR_PRESETS,
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    DEFAULT_LOGO_X,
    DEFAULT_LOGO_Y,
    FINAL_H,
    FINAL_W,
    TEMP_DIR,
)
from core.ffmpeg_utils import CancelledError, get_duration
from core.filters import LogoOverlay, normalize_logos, resolve_blur_preset
from core.montage.encoders import encode_clip_silent
from core.timecodes import compute_clip_window, resolve_clip_path


def encode_all_clips(
    *,
    entries: list[tuple[str, str, float]],
    raw_dir: str | Path | Sequence[Path | str],
    trim_end: float,
    debug_labels: bool,
    blur_preset: str,
    blur_strength: int,
    logos: Sequence[LogoOverlay] | None = None,
    logo_file: Path | None = None,
    logo_x: float = DEFAULT_LOGO_X,
    logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE,
    logo_opacity: float = DEFAULT_LOGO_OPACITY,
    max_clips_dur: float | None = None,
    log: Callable[[str], None],
    on_step: Callable[[int, str], None],
    cancel_event: threading.Event | None,
) -> tuple[list[Path], int]:
    """Кодує знайдені кліпи у TEMP_DIR (з урахуванням ліміту max_clips_dur)."""
    clip_segments: list[Path] = []
    done = 0
    acc_dur = 0.0
    active_logos = normalize_logos(
        logos=logos,
        logo_file=logo_file,
        logo_x=logo_x,
        logo_y=logo_y,
        logo_scale=logo_scale,
        logo_opacity=logo_opacity,
    )

    log("\n--- Етап 1: покадрове кодування кліпів ---")
    pk = (blur_preset or "none").strip().lower()
    if pk in BLUR_PRESETS and pk != "none":
        log(f"  Блюр: {BLUR_PRESETS[pk][0]} (сила {max(2, min(60, int(blur_strength)))})")
    if len(active_logos) == 1:
        lg = active_logos[0]
        log(
            f"  Логотип: {lg.file.name} (розмір {lg.scale:.0f}%, "
            f"прозорість {lg.opacity * 100:.0f}%, позиція {round(lg.x * FINAL_W)}x{round(lg.y * FINAL_H)})"
        )
    elif len(active_logos) > 1:
        log(f"  Логотипи ({len(active_logos)}):")
        for i, lg in enumerate(active_logos, 1):
            log(
                f"    {i}. {lg.file.name} (розмір {lg.scale:.0f}%, "
                f"прозорість {lg.opacity * 100:.0f}%, позиція {round(lg.x * FINAL_W)}x{round(lg.y * FINAL_H)})"
            )

    for idx, (fname, pos, dur) in enumerate(entries, 1):
        if cancel_event is not None and cancel_event.is_set():
            raise CancelledError("Операцію скасовано користувачем.")

        src = resolve_clip_path(raw_dir, fname)
        if src is None:
            log(f"  [ПРОПУСК] Не знайдено файл: {fname}")
            if max_clips_dur is None:
                done += 1
                on_step(done, f"Пропуск: {fname}")
            continue

        clip_dur = get_duration(src)
        start, actual_dur = compute_clip_window(clip_dur, pos, dur, trim_end)
        if actual_dur <= 0.05:
            log(f"  [ПРОПУСК] {fname}: після обрізки не залишилося відео ({clip_dur:.2f} с)")
            if max_clips_dur is None:
                done += 1
                on_step(done, f"Пропуск: {fname}")
            continue

        if max_clips_dur is not None and acc_dur + actual_dur > max_clips_dur + 1e-6:
            log(
                f"  [ЛІМІТ] Досягнуто бажаної тривалості кліпів "
                f"({acc_dur:.1f} / {max_clips_dur:.1f} с, взято {len(clip_segments)} із {len(entries)})"
            )
            break

        seg = TEMP_DIR / f"clip_{idx:04d}.mp4"
        clip_blur_preset = resolve_blur_preset(blur_preset, filename=src.name)
        blur_note = (
            f" [блюр: {BLUR_PRESETS[clip_blur_preset][0]}]"
            if pk == "auto" and clip_blur_preset in BLUR_PRESETS
            else ""
        )
        log(f"  [{idx}/{len(entries)}] {fname} ({start:.2f} -> {start + actual_dur:.2f} с із {clip_dur:.2f} с){blur_note}")
        on_step(done, f"Кліп [{len(clip_segments) + 1}] {fname}")
        encode_clip_silent(
            src, seg, start, actual_dur,
            label=fname if debug_labels else None,
            blur_preset=clip_blur_preset, blur_strength=blur_strength,
            logos=active_logos,
            cancel_event=cancel_event,
        )
        clip_segments.append(seg)
        acc_dur += actual_dur
        done += 1
        on_step(done, f"Кліп [{len(clip_segments)}] {fname}")

    return clip_segments, done
