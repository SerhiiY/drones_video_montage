"""Текстові підказки поруч із полями інтро, аутро, музики та логотипу."""

from pathlib import Path

from core.paths import parse_timecode
from ui.models import MontageForm, get_effective_logos, plural_logos


def update_logo_hint(form: MontageForm) -> None:
    if form.lbl_logo_info is None:
        return
    logos = get_effective_logos(form)
    if not logos:
        form.lbl_logo_info.config(text="Не вибрано")
        return

    suffix = "" if form.use_logo.get() else " (вимкнено)"
    if len(logos) == 1:
        lg = logos[0]
        name = Path(lg.file).name
        if len(name) > 36:
            name = name[:33] + "..."
        op = lg.opacity * 100.0
        form.lbl_logo_info.config(text=f"{name} ({lg.scale:.0f}%, {op:.0f}%){suffix}")
    else:
        names = ", ".join(Path(lg.file).name for lg in logos)
        if len(names) > 48:
            names = names[:45] + "..."
        form.lbl_logo_info.config(text=f"{plural_logos(len(logos))}: {names}{suffix}")


def update_media_hints(app, form: MontageForm, clips_block_dur: float) -> None:
    for use_var, file_var, start_var, dur_var, lbl in (
        (form.use_intro, form.intro_file_var, form.intro_start_var, form.intro_dur_var, form.lbl_intro_info),
        (form.use_outro, form.outro_file_var, form.outro_start_var, form.outro_dur_var, form.lbl_outro_info),
    ):
        if lbl is None:
            continue
        file_dur = app._get_cached_duration(file_var.get().strip())
        if file_dur is None:
            lbl.config(text="")
            continue
        try:
            st = max(0.0, parse_timecode(start_var.get()))
            dr = max(0.0, parse_timecode(dur_var.get()))
            warn = ", > довжини!" if (use_var.get() and st + dr > file_dur + 0.05) else ""
            lbl.config(text=f"({file_dur:.1f} с{warn})")
        except ValueError:
            lbl.config(text=f"({file_dur:.1f} с)")

    if form.lbl_music_info:
        music_dur = app._get_cached_duration(form.music_file_var.get().strip())
        if music_dur is None:
            form.lbl_music_info.config(text="")
            return
        try:
            m_start = max(0.0, parse_timecode(form.music_start_var.get()))
        except ValueError:
            m_start = 0.0
        if form.use_music.get() and clips_block_dur > 0:
            status = "вистачить" if max(0.0, music_dur - m_start) >= clips_block_dur else "зациклиться!"
            form.lbl_music_info.config(text=f"({music_dur:.0f} с, {status})")
        else:
            form.lbl_music_info.config(text=f"({music_dur:.0f} с)")
