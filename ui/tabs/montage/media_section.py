"""Блок 3 вкладок монтажу: заставки та аудіодоріжка (Інтро / Аутро / Музика)."""

import tkinter as tk
from tkinter import ttk

from ui.models import MontageForm
from ui.tabs.widgets import configure_form_grid


def _build_media_row(
    parent: ttk.Frame,
    row: int,
    title: str,
    use_var: tk.BooleanVar,
    file_var: tk.StringVar,
    start_var: tk.StringVar,
    param_label: str,
    param_var: tk.StringVar,
    on_toggle,
    on_browse,
) -> tuple[list[ttk.Widget], ttk.Label]:
    ttk.Checkbutton(parent, text=title, variable=use_var, command=on_toggle).grid(
        row=row, column=0, sticky=tk.W, pady=3
    )
    ent_file = ttk.Entry(parent, textvariable=file_var)
    ent_file.grid(row=row, column=1, sticky=tk.EW, padx=(10, 4), pady=3)
    btn = ttk.Button(parent, text="...", width=3, command=on_browse)
    btn.grid(row=row, column=2, pady=3)
    ttk.Label(parent, text="Старт", style="Hint.TLabel").grid(row=row, column=3, padx=(8, 3))
    ent_start = ttk.Entry(parent, textvariable=start_var, width=6)
    ent_start.grid(row=row, column=4, pady=3)
    ttk.Label(parent, text=param_label, style="Hint.TLabel").grid(row=row, column=5, padx=(8, 3))
    ent_param = ttk.Entry(parent, textvariable=param_var, width=6)
    ent_param.grid(row=row, column=6, pady=3)
    lbl_info = ttk.Label(parent, text="", style="Hint.TLabel", width=16)
    lbl_info.grid(row=row, column=7, padx=(6, 0), sticky=tk.W)
    return [ent_file, btn, ent_start, ent_param], lbl_info


def build_media_section(app, tab: ttk.Frame, form: MontageForm, row: int) -> None:
    """Додає 3-рядкову сітку Інтро / Аутро / Музика з вирівнюванням під загальну сітку."""
    media = ttk.Frame(tab)
    media.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
    configure_form_grid(media)

    def toggle() -> None:
        app._toggle_media_fields(form)

    form.intro_widgets, form.lbl_intro_info = _build_media_row(
        media, 0, "Інтро", form.use_intro, form.intro_file_var,
        form.intro_start_var, "Довжина", form.intro_dur_var,
        toggle, lambda: app._browse_intro(form),
    )
    form.outro_widgets, form.lbl_outro_info = _build_media_row(
        media, 1, "Аутро", form.use_outro, form.outro_file_var,
        form.outro_start_var, "Довжина", form.outro_dur_var,
        toggle, lambda: app._browse_outro(form),
    )
    form.music_widgets, form.lbl_music_info = _build_media_row(
        media, 2, "Музика", form.use_music, form.music_file_var,
        form.music_start_var, "Гучн.", form.music_vol_var,
        toggle, lambda: app._browse_music(form),
    )
