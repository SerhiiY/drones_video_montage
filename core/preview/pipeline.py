"""Основний пайплайн генерації пачок прев'ю-відео."""

import shutil
import threading
from collections.abc import Callable, Sequence
from pathlib import Path

from core.config import DEFAULT_PREFIX, DEFAULT_TRIM_END, PREVIEW_TEMP_DIR, VIDEO_EXTS
from core.ffmpeg_text import find_font_filter
from core.ffmpeg_utils import CancelledError, run_ffmpeg, write_concat_list
from core.paths import collect_clips_with_roots, parse_raw_dirs
from core.preview.batches import (
    encode_preview_clip,
    format_preview_rel_name,
    split_into_batches,
)


def run_preview_job(
    raw_dir: str | Path | Sequence[Path | str],
    preview_dir: Path,
    num_batches: int,
    prefix: str = DEFAULT_PREFIX,
    recursive: bool = False,
    trim_end: float = DEFAULT_TRIM_END,
    interleave: bool = True,
    log: Callable[[str], None] = print,
    progress_cb: Callable[[int, int, str], None] | None = None,
    cancel_event: threading.Event | None = None,
) -> list[Path]:
    """Основна логіка генерації прев'ю (використовується і в консолі, і в GUI)."""
    dirs = [d for d in parse_raw_dirs(raw_dir) if d.exists() and d.is_dir()]
    if not dirs:
        raise ValueError("Не знайдено жодної існуючої папки з вихідними файлами.")

    clips_with_roots = collect_clips_with_roots(dirs, recursive)
    if not clips_with_roots:
        joined = ", ".join(str(d) for d in dirs)
        raise ValueError(
            f"В обраних папках ({joined}) не знайдено відеофайлів ({', '.join(sorted(VIDEO_EXTS))})."
        )

    dir_names = [d.name.lower() for d in dirs]
    unique_names = all(bool(n) for n in dir_names) and len(set(dir_names)) == len(dir_names)
    num_batches = max(1, min(num_batches, len(clips_with_roots)))
    batches = split_into_batches(clips_with_roots, num_batches, interleave=interleave)

    preview_dir.mkdir(parents=True, exist_ok=True)
    if PREVIEW_TEMP_DIR.exists():
        shutil.rmtree(PREVIEW_TEMP_DIR)
    PREVIEW_TEMP_DIR.mkdir()

    font_opt = find_font_filter()
    total = len(clips_with_roots) + num_batches
    done = 0
    created: list[Path] = []
    def step(msg: str) -> None:
        if progress_cb:
            progress_cb(done, total, msg)

    try:
        for b_idx, batch in enumerate(batches):
            encoded_parts: list[Path] = []
            log(f"\n--- Пачка {b_idx + 1}/{num_batches} ({len(batch)} кліпів) ---")

            for i, (root_d, clip) in enumerate(batch, 1):
                if cancel_event is not None and cancel_event.is_set():
                    raise CancelledError("Операцію скасовано користувачем.")
                rel_name = format_preview_rel_name(clip, root_d, dirs, recursive, unique_names)
                part_out = PREVIEW_TEMP_DIR / f"b{b_idx:02d}_{i:04d}.mp4"
                step(f"Пачка {b_idx + 1}/{num_batches}: [{i}/{len(batch)}] {rel_name}")

                ok, clip_dur = encode_preview_clip(
                    clip, part_out, rel_name, font_opt, trim_end, cancel_event
                )
                done += 1
                if not ok:
                    log(f"  [ПРОПУСК] {rel_name}: довжина ({clip_dur:.2f} с) менша за обрізку ({trim_end:.2f} с)")
                    step(f"Пропуск {rel_name}")
                    continue

                encoded_parts.append(part_out)
                log(f"  [{i}/{len(batch)}] {rel_name}")
                step(f"Пачка {b_idx + 1}/{num_batches}: [{i}/{len(batch)}] {rel_name}")

            if not encoded_parts:
                log(f"  Пачка {b_idx + 1} порожня після фільтрації — пропущена.")
                done += 1
                continue

            list_file = PREVIEW_TEMP_DIR / f"batch_{b_idx + 1:02d}.txt"
            write_concat_list(encoded_parts, list_file)
            batch_out = (
                preview_dir / f"{prefix}.mp4"
                if num_batches == 1
                else preview_dir / f"{prefix}_{b_idx + 1:02d}.mp4"
            )
            step(f"Склейка {batch_out.name}...")
            run_ffmpeg(
                ["-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(batch_out)],
                cancel_event=cancel_event,
            )
            done += 1
            created.append(batch_out)
            log(f"Готово: {batch_out}")
            step(f"Готово: {batch_out.name}")
    finally:
        if PREVIEW_TEMP_DIR.exists():
            shutil.rmtree(PREVIEW_TEMP_DIR)

    log("\nУсі прев'ю готові.")
    return created
