"""Підрахунок кліпів, BPM, ліміту довжини та підсумкових параметрів форми монтажу."""

from pathlib import Path

from core.config import DEFAULT_CLIP_DUR
from core.paths import collect_clips, parse_raw_dirs, parse_timecode
from core.timecodes import fit_entries_to_budget, parse_selected_list, resolve_clip_path
from ui.controllers.form_summary import set_form_summary
from ui.controllers.media_hints import update_media_hints
from ui.models import MontageForm
from ui.prompt_builder import compute_recommended_bpms


def _safe_dur(var, default: float, lo: float) -> float:
    try:
        return max(lo, parse_timecode(var.get()))
    except ValueError:
        return default


def _parse_target_dur(form: MontageForm) -> float | None:
    raw = form.target_dur_var.get().strip()
    if not raw:
        return None
    try:
        val = parse_timecode(raw)
        return val if val > 0 else None
    except ValueError:
        return None


def _count_found(existing_dirs: list[Path], entries: list) -> int:
    name_index: dict[str, Path] | None = None
    found = 0
    for fname, _, _ in entries:
        if resolve_clip_path(existing_dirs, fname, name_index={}) is not None:
            found += 1
            continue
        if name_index is None:
            name_index = {p.name.lower(): p for p in collect_clips(existing_dirs, recursive=True)}
        if Path(fname).name.lower() in name_index:
            found += 1
    return found


def _clear_summary(app, form: MontageForm, intro: float, outro: float, target: float | None) -> None:
    set_form_summary(
        form, selected_clips=0, total_clips=0, clips_dur=0.0,
        intro_dur=intro, outro_dur=outro, target_dur=target,
    )
    update_media_hints(app, form, 0.0)


def refresh_form_stats(app, form: MontageForm) -> None:
    try:
        clip_dur = max(0.1, parse_timecode(form.clip_dur_var.get()))
        bpm_txt = " / ".join(str(b) for b in compute_recommended_bpms(clip_dur))
        if form.bpm_hint:
            form.bpm_hint.config(text=f"{bpm_txt} BPM" if bpm_txt else "")
    except ValueError:
        clip_dur = DEFAULT_CLIP_DUR
        if form.bpm_hint:
            form.bpm_hint.config(text="")

    intro_dur = _safe_dur(form.intro_dur_var, 0.0, 0.0) if form.use_intro.get() else 0.0
    outro_dur = _safe_dur(form.outro_dur_var, 0.0, 0.0) if form.use_outro.get() else 0.0
    target_dur = _parse_target_dur(form)
    max_clips = None if target_dur is None else max(0.0, target_dur - intro_dur - outro_dur)

    raw_dirs = parse_raw_dirs(form.raw_var.get())
    existing_dirs = [d for d in raw_dirs if d.exists() and d.is_dir()]

    folder_clips: list[Path] = []
    if form.is_manual and form.folder_hint is not None:
        recursive = bool(form.recursive_var.get()) if form.recursive_var else False
        if existing_dirs:
            folder_clips = collect_clips(existing_dirs, recursive=recursive)
            form.last_folder_count = len(folder_clips)
            miss = len(raw_dirs) - len(existing_dirs)
            txt = (
                f"Знайдено відео: {len(folder_clips)}"
                if len(raw_dirs) == 1
                else f"Папок: {len(existing_dirs)}{f' (немає: {miss})' if miss else ''} · відео: {len(folder_clips)}"
            )
            form.folder_hint.config(text=txt)
        else:
            form.last_folder_count = 0
            form.folder_hint.config(text="Папку не знайдено")

    list_path = Path(form.list_var.get().strip())
    if not list_path.exists() or not list_path.is_file():
        form.last_clip_count = 0
        if form.is_manual and folder_clips:
            selected, clips_dur = fit_entries_to_budget([(p.name, "end", None) for p in folder_clips], clip_dur, max_clips)
            form.last_clip_count = len(selected)
            if form.list_hint:
                form.list_hint.config(text="Список не створено — створиться при збірці")
            set_form_summary(
                form, selected_clips=len(selected), total_clips=len(folder_clips),
                clips_dur=clips_dur, intro_dur=intro_dur, outro_dur=outro_dur,
                target_dur=target_dur, from_folders=True,
            )
            update_media_hints(app, form, clips_dur)
        else:
            if form.list_hint:
                form.list_hint.config(text="Список не створено" if form.is_manual else "Файл списку не знайдено")
            _clear_summary(app, form, intro_dur, outro_dur, target_dur)
        return

    try:
        entries = parse_selected_list(list_path, log=lambda _: None)
    except Exception as err:
        form.last_clip_count = 0
        if form.list_hint:
            form.list_hint.config(text=f"Помилка читання: {err}")
        _clear_summary(app, form, intro_dur, outro_dur, target_dur)
        return

    selected, clips_dur = fit_entries_to_budget(entries, clip_dur, max_clips)
    form.last_clip_count = len(selected)
    if existing_dirs:
        miss = len(entries) - _count_found(existing_dirs, entries)
        info = f" · не знайдено: {miss}" if miss > 0 else " · усі знайдені"
        if not form.is_manual and len(raw_dirs) > 1:
            info = f" · папок: {len(existing_dirs)}{info}"
    else:
        info = " · папку не знайдено"

    if form.list_hint:
        form.list_hint.config(text=f"У списку: {len(entries)}{info}")
    set_form_summary(
        form, selected_clips=len(selected), total_clips=len(entries),
        clips_dur=clips_dur, intro_dur=intro_dur, outro_dur=outro_dur, target_dur=target_dur,
    )
    update_media_hints(app, form, clips_dur)
