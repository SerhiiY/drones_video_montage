"""Кеш тривалостей медіа, пошук першого кліпу та перемикання активності полів."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from core.ffmpeg_utils import get_duration
from core.paths import collect_clips, parse_raw_dirs
from core.timecodes import parse_selected_list, resolve_clip_path
from ui.controllers.media_hints import update_logo_hint
from ui.models import MontageForm, blur_preset_key


def get_cached_duration(cache: dict[str, float], path_str: str) -> float | None:
    if not path_str:
        return None
    key = str(Path(path_str).resolve())
    if key in cache:
        return cache[key]
    p = Path(path_str)
    if not p.is_file():
        return None
    try:
        dur = get_duration(p)
        cache[key] = dur
        return dur
    except Exception:
        return None


def probe_media_duration(
    app,
    file_path: Path,
    label: ttk.Label,
    dur_var: tk.StringVar | None,
    form: MontageForm,
) -> None:
    try:
        dur = get_duration(file_path)
        app._media_durations[str(file_path.resolve())] = dur
        label.config(text=f"({dur:.1f} с)")
        if dur_var is not None:
            dur_var.set(f"{min(5.0, round(dur, 2)):.1f}" if dur > 5.0 else f"{dur:.2f}")
        app._refresh_form_stats(form)
    except Exception:
        label.config(text="")


def find_first_preview_clip(form: MontageForm) -> Path | None:
    raw_dirs = parse_raw_dirs(form.raw_var.get())
    list_path = Path(form.list_var.get().strip())
    if list_path.exists() and list_path.is_file():
        try:
            for fname, _, _ in parse_selected_list(list_path, log=lambda _: None):
                p = resolve_clip_path(raw_dirs, fname)
                if p is not None and p.exists():
                    return p
        except Exception:
            pass
    recursive = form.recursive_var.get() if form.recursive_var is not None else False
    clips = collect_clips(raw_dirs, recursive=recursive)
    return clips[0] if clips else None


def toggle_blur_fields(form: MontageForm) -> None:
    if form.blur_strength_entry is None:
        return
    state = tk.DISABLED if blur_preset_key(form.blur_preset_var.get()) == "none" else tk.NORMAL
    form.blur_strength_entry.config(state=state)


def toggle_media_fields(app, form: MontageForm) -> None:
    for flag, widgets in (
        (form.use_intro.get(), form.intro_widgets),
        (form.use_outro.get(), form.outro_widgets),
        (form.use_music.get(), form.music_widgets),
        (form.use_logo.get(), form.logo_widgets),
    ):
        state = tk.NORMAL if flag else tk.DISABLED
        for w in widgets:
            w.config(state=state)
    update_logo_hint(form)
    toggle_blur_fields(form)
    app._refresh_form_stats(form)
