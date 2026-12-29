"""Статистика та підказки пачок на вкладці «1. Прев'ю»."""

import math

from core.config import DEFAULT_MAX_CLIPS_PER_BATCH, DEFAULT_PREFIX
from core.paths import collect_clips, parse_raw_dirs


def refresh_preview_stats(app, update_batches: bool = False) -> None:
    dirs = parse_raw_dirs(app.pv_raw_var.get())
    existing = [d for d in dirs if d.exists() and d.is_dir()]
    missing = len(dirs) - len(existing)

    clips = collect_clips(existing, app.pv_recursive_var.get())
    app._pv_clips_count = len(clips)
    if not existing:
        app.pv_count_label.config(text="Папку не знайдено")
        app.pv_batch_hint.config(text="")
        update_batch_hint(app)
        return

    if len(dirs) == 1:
        app.pv_count_label.config(text=f"Знайдено відео: {len(clips)}")
    else:
        miss_txt = f" (не знайдено: {missing})" if missing else ""
        app.pv_count_label.config(text=f"Папок: {len(existing)}{miss_txt} · відео: {len(clips)}")
    if update_batches and clips:
        app.pv_batches_var.set(str(max(1, math.ceil(len(clips) / DEFAULT_MAX_CLIPS_PER_BATCH))))
    update_batch_hint(app)


def update_batch_hint(app) -> None:
    prefix = app.pv_prefix_var.get().strip() or DEFAULT_PREFIX
    total = app._pv_clips_count
    try:
        raw_n = int(app.pv_batches_var.get())
    except ValueError:
        app.pv_batch_hint.config(text="Введіть ціле число")
        app.pv_prefix_hint.config(text="")
        return
    if raw_n < 1:
        app.pv_batch_hint.config(text="Має бути >= 1")
        app.pv_prefix_hint.config(text="")
        return

    n = min(raw_n, total) if total > 0 else raw_n
    app.pv_prefix_hint.config(
        text=f"→ {prefix}.mp4" if n == 1 else f"→ {prefix}_01.mp4 … {prefix}_{n:02d}.mp4"
    )
    if total <= 0:
        app.pv_batch_hint.config(text="")
        return
    base, rem = divmod(total, n)
    app.pv_batch_hint.config(text=f"по {base} кліп(ів)" if rem == 0 else f"по {base}–{base + 1} кліп(ів)")
