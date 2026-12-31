"""Блок 1 вкладок монтажу: джерела відео та файл списку / таймкодів."""

import tkinter as tk
from tkinter import ttk

from ui.models import MontageForm
from ui.tabs.montage.layout import build_shared_montage_sections
from ui.tabs.widgets import build_file_list_row, build_raw_dirs_row, configure_form_grid


def build_ai_montage_tab(app, tab: ttk.Frame, form: MontageForm) -> None:
    """Верхня частина вкладки «ШІ → 3. Монтаж»."""
    configure_form_grid(tab)

    build_raw_dirs_row(
        app.root, tab, row=0, label_text="Вихідні файли",
        raw_var=form.raw_var, on_change=lambda: app._refresh_form_stats(form),
    )
    form.timecodes_combo = build_file_list_row(
        tab, row=1, label_text="Список кліпів", list_var=form.list_var,
        on_select=lambda name: app._select_form_timecode(form, name),
        on_add=lambda: app._create_form_timecode(form),
        on_browse=lambda: app._browse_form_list(form), on_open=app._open_path,
    )
    app._refresh_timecodes_list(form)

    form.list_hint = ttk.Label(tab, text="", style="Hint.TLabel")
    form.list_hint.grid(row=2, column=1, columnspan=2, sticky=tk.W, padx=(10, 0), pady=(0, 2))

    build_shared_montage_sections(app, tab, form, start_row=3)


def build_manual_tab(app, tab: ttk.Frame, form: MontageForm) -> None:
    """Верхня частина вкладки «Ручний»."""
    configure_form_grid(tab)

    build_raw_dirs_row(
        app.root, tab, row=0, label_text="Папки з відео",
        raw_var=form.raw_var, on_change=lambda: app._refresh_form_stats(form),
    )

    folder_opts = ttk.Frame(tab)
    folder_opts.grid(row=1, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=(0, 4))
    assert form.recursive_var is not None
    ttk.Checkbutton(
        folder_opts, text="Включаючи підпапки", variable=form.recursive_var,
        command=lambda: app._refresh_form_stats(form),
    ).pack(side=tk.LEFT)
    form.folder_hint = ttk.Label(folder_opts, text="", style="Hint.TLabel")
    form.folder_hint.pack(side=tk.LEFT, padx=(14, 0))

    form.timecodes_combo = build_file_list_row(
        tab, row=2, label_text="Файл таймкодів", list_var=form.list_var,
        on_select=lambda name: app._select_form_timecode(form, name),
        on_add=lambda: app._create_form_timecode(form),
        on_browse=lambda: app._browse_form_list(form), on_open=app._open_path,
    )
    app._refresh_timecodes_list(form)

    gen_row = ttk.Frame(tab)
    gen_row.grid(row=3, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=(2, 2))
    form.btn_gen_list = ttk.Button(
        gen_row, text="Згенерувати таймкоди",
        command=lambda: app._generate_manual_timecodes(form),
    )
    form.btn_gen_list.pack(side=tk.LEFT)
    assert form.randomize_var is not None
    ttk.Checkbutton(gen_row, text="Перемішати", variable=form.randomize_var).pack(
        side=tk.LEFT, padx=(10, 0)
    )
    form.list_hint = ttk.Label(gen_row, text="", style="Hint.TLabel")
    form.list_hint.pack(side=tk.LEFT, padx=(12, 0))

    build_shared_montage_sections(app, tab, form, start_row=4)
