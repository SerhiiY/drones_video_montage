"""Компонування секцій монтажу за порядком пайплайна: кліпи → медіа → вивід."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from ui.models import MontageForm
from ui.tabs.montage.fx_section import build_fx_section
from ui.tabs.montage.media_section import build_media_section


def build_shared_montage_sections(
    app, tab: ttk.Frame, form: MontageForm, start_row: int
) -> None:
    r = start_row

    # Блок 2: Кліпи та кадр (довжина/BPM, бажана довжина, блюр, логотип)
    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=r, column=0, columnspan=3, sticky=tk.EW, pady=7)
    r += 1
    build_fx_section(app, tab, form, row=r)
    r += 1

    # Блок 3: Заставки та музика (Інтро / Аутро / Музика)
    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=r, column=0, columnspan=3, sticky=tk.EW, pady=7)
    r += 1
    build_media_section(app, tab, form, row=r)
    r += 1

    # Блок 4: Підсумковий файл, запуск і велика підсумкова інформація
    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=r, column=0, columnspan=3, sticky=tk.EW, pady=7)
    r += 1

    ttk.Label(tab, text="Підсумковий файл").grid(row=r, column=0, sticky=tk.W, pady=3)
    ttk.Entry(tab, textvariable=form.output_var).grid(
        row=r, column=1, sticky=tk.EW, padx=(10, 6), pady=3
    )
    ttk.Button(
        tab, text="Зберегти як...", command=lambda: app._browse_form_output(form)
    ).grid(row=r, column=2, pady=3)
    r += 1

    btn_row = ttk.Frame(tab)
    btn_row.grid(row=r, column=0, columnspan=3, sticky=tk.EW, pady=(8, 0))
    btn_row.columnconfigure(2, weight=1)

    form.btn_start = ttk.Button(
        btn_row, text="Зібрати монтаж", style="Accent.TButton",
        command=lambda: app._start_montage(form),
    )
    form.btn_start.grid(row=0, column=0, sticky=tk.W)
    ttk.Button(
        btn_row, text="Папка виводу",
        command=lambda: app._open_path(Path(form.output_var.get()).resolve().parent),
    ).grid(row=0, column=1, padx=(8, 12), sticky=tk.W)

    summary_box = ttk.Frame(btn_row)
    summary_box.grid(row=0, column=2, sticky=tk.E)
    form.total_hint = ttk.Label(summary_box, text="", style="Summary.TLabel", anchor=tk.E)
    form.total_hint.pack(anchor=tk.E)
    form.total_details_hint = ttk.Label(
        summary_box, text="", style="SummaryMeta.TLabel", anchor=tk.E
    )
    form.total_details_hint.pack(anchor=tk.E)

    for var in (
        form.raw_var, form.list_var, form.clip_dur_var, form.target_dur_var,
        form.intro_start_var, form.intro_dur_var,
        form.outro_start_var, form.outro_dur_var,
        form.music_start_var, form.logo_file_var,
    ):
        var.trace_add("write", lambda *_, f=form: app._refresh_form_stats(f))
