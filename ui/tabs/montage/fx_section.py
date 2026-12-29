"""Блок 2 вкладок монтажу: параметри кліпів і кадру (довжина/BPM, ліміт, блюр, логотип)."""

import tkinter as tk
from tkinter import ttk

from core.config import BLUR_PRESETS
from ui.models import MontageForm, SHOW_DEBUG_LABELS_OPTION, SHOW_TRIM_END_FIELD
from ui.tabs.widgets import configure_form_grid


def build_fx_section(app, tab: ttk.Frame, form: MontageForm, row: int) -> None:
    """Єдина секція обробки кліпів: довжина/BPM, бажана довжина, блюр і логотип."""
    box = ttk.Frame(tab)
    box.grid(row=row, column=0, columnspan=3, sticky=tk.EW)
    configure_form_grid(box)

    r = 0

    # Рядок: Довжина кліпу + BPM (+ опційно обрізка кінця)
    ttk.Label(box, text="Довжина кліпу (с)").grid(row=r, column=0, sticky=tk.W, pady=3)
    cut_row = ttk.Frame(box)
    cut_row.grid(row=r, column=1, columnspan=4, sticky=tk.EW, padx=(10, 0), pady=3)

    ttk.Entry(cut_row, textvariable=form.clip_dur_var, width=7).pack(side=tk.LEFT)
    ttk.Button(
        cut_row, text="BPM", style="Small.TButton",
        command=lambda: app._open_bpm_calculator(form),
    ).pack(side=tk.LEFT, padx=(6, 0))
    form.bpm_hint = ttk.Label(cut_row, text="", style="Hint.TLabel")
    form.bpm_hint.pack(side=tk.LEFT, padx=(8, 0))

    if SHOW_TRIM_END_FIELD:
        ttk.Entry(cut_row, textvariable=form.trim_end_var, width=7).pack(side=tk.RIGHT)
        ttk.Label(cut_row, text="Обрізка кінця (с)").pack(side=tk.RIGHT, padx=(12, 6))
    r += 1

    # Рядок: Бажана загальна довжина відео (враховує інтро й аутро)
    ttk.Label(box, text="Бажана загальна довжина").grid(row=r, column=0, sticky=tk.W, pady=3)
    target_row = ttk.Frame(box)
    target_row.grid(row=r, column=1, columnspan=4, sticky=tk.EW, padx=(10, 0), pady=3)
    ttk.Entry(target_row, textvariable=form.target_dur_var, width=7).pack(side=tk.LEFT)
    ttk.Label(
        target_row, text="с або мм:сс (порожньо — усі кліпи зі списку)", style="Hint.TLabel"
    ).pack(side=tk.LEFT, padx=(8, 0))
    r += 1

    if SHOW_DEBUG_LABELS_OPTION:
        ttk.Checkbutton(
            box, text="Підписи файлів у кадрі (тест)", variable=form.debug_var
        ).grid(row=r, column=1, columnspan=4, sticky=tk.W, padx=(10, 0), pady=(0, 3))
        r += 1

    # Рядок: Блюр
    ttk.Label(box, text="Блюр (OSD / краї)").grid(row=r, column=0, sticky=tk.W, pady=3)
    blur_row = ttk.Frame(box)
    blur_row.grid(row=r, column=1, columnspan=4, sticky=tk.EW, padx=(10, 0), pady=3)

    blur_combo = ttk.Combobox(
        blur_row,
        textvariable=form.blur_preset_var,
        values=[label for label, _ in BLUR_PRESETS.values()],
        state="readonly",
        width=42,
    )
    blur_combo.pack(side=tk.LEFT)

    def _on_blur_select(_e=None) -> None:
        app._toggle_blur_fields(form)
        app._refresh_form_stats(form)

    blur_combo.bind("<<ComboboxSelected>>", _on_blur_select)

    ttk.Label(blur_row, text="Сила", style="Hint.TLabel").pack(side=tk.LEFT, padx=(10, 4))
    form.blur_strength_entry = ttk.Entry(blur_row, textvariable=form.blur_strength_var, width=5)
    form.blur_strength_entry.pack(side=tk.LEFT)
    r += 1

    # Рядок: Логотип
    ttk.Checkbutton(
        box, text="Логотип", variable=form.use_logo,
        command=lambda: app._toggle_media_fields(form),
    ).grid(row=r, column=0, sticky=tk.W, pady=3)

    ent_logo = ttk.Entry(box, textvariable=form.logo_file_var)
    ent_logo.grid(row=r, column=1, sticky=tk.EW, padx=(10, 4), pady=3)

    btn_logo = ttk.Button(box, text="...", width=3, command=lambda: app._browse_logo(form))
    btn_logo.grid(row=r, column=2, pady=3)

    ttk.Button(
        box, text="Розмістити...", style="Small.TButton",
        command=lambda: app._open_logo_placer(form),
    ).grid(row=r, column=3, padx=(6, 0), pady=3)

    form.lbl_logo_info = ttk.Label(box, text="", style="Hint.TLabel", width=18)
    form.lbl_logo_info.grid(row=r, column=4, padx=(8, 0), sticky=tk.W, pady=3)
    form.logo_widgets = [ent_logo, btn_logo]
