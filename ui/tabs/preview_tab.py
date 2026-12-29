"""Вкладка «ШІ → 1. Прев'ю»: джерела → пачки → вивід і запуск."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from core.config import (
    DEFAULT_PREFIX, DEFAULT_PREVIEW_DIR, DEFAULT_RAW_DIR, DEFAULT_TRIM_END,
    PREVIEW_FPS, PREVIEW_H, PREVIEW_W,
)
from ui.models import SHOW_TRIM_END_FIELD
from ui.tabs.widgets import build_raw_dirs_row, configure_form_grid


def build_preview_tab(app, tab: ttk.Frame) -> None:
    configure_form_grid(tab)

    # 1. Вхідні відео
    app.pv_raw_var = tk.StringVar(value=DEFAULT_RAW_DIR)
    build_raw_dirs_row(
        app.root, tab, row=0, label_text="Вихідні файли",
        raw_var=app.pv_raw_var,
        on_change=lambda: app._refresh_preview_stats(update_batches=True),
    )

    sub_row = ttk.Frame(tab)
    sub_row.grid(row=1, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=(0, 4))
    app.pv_recursive_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(
        sub_row, text="Включаючи підпапки", variable=app.pv_recursive_var,
        command=app._refresh_preview_stats,
    ).pack(side=tk.LEFT)
    app.pv_count_label = ttk.Label(sub_row, text="", style="Hint.TLabel")
    app.pv_count_label.pack(side=tk.LEFT, padx=(14, 0))

    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=2, column=0, columnspan=3, sticky=tk.EW, pady=8)

    # 2. Розбиття на пачки
    ttk.Label(tab, text="Пачок прев'ю").grid(row=3, column=0, sticky=tk.W, pady=3)
    batch_row = ttk.Frame(tab)
    batch_row.grid(row=3, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=3)

    app.pv_batches_var = tk.StringVar(value="1")
    app.pv_batches_spin = ttk.Spinbox(
        batch_row, from_=1, to=999, width=6,
        textvariable=app.pv_batches_var, command=app._update_batch_hint,
    )
    app.pv_batches_spin.pack(side=tk.LEFT)
    app.pv_batch_hint = ttk.Label(batch_row, text="", style="Hint.TLabel")
    app.pv_batch_hint.pack(side=tk.LEFT, padx=(8, 16))

    app.pv_interleave_var = tk.BooleanVar(value=True)
    ttk.Checkbutton(
        batch_row, text="Перемішувати типи відео", variable=app.pv_interleave_var,
    ).pack(side=tk.LEFT)

    app.pv_trim_end_var = tk.StringVar(value=str(DEFAULT_TRIM_END))
    if SHOW_TRIM_END_FIELD:
        ttk.Entry(batch_row, textvariable=app.pv_trim_end_var, width=6).pack(side=tk.RIGHT)
        ttk.Label(batch_row, text="Обрізка кінця (с)").pack(side=tk.RIGHT, padx=(12, 6))

    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=3, sticky=tk.EW, pady=8)

    # 3. Вивід і запуск
    ttk.Label(tab, text="Папка прев'ю").grid(row=5, column=0, sticky=tk.W, pady=3)
    app.pv_out_var = tk.StringVar(value=DEFAULT_PREVIEW_DIR)
    ttk.Entry(tab, textvariable=app.pv_out_var).grid(row=5, column=1, sticky=tk.EW, padx=(10, 6), pady=3)
    ttk.Button(tab, text="Огляд...", command=app._browse_pv_out).grid(row=5, column=2, pady=3)

    ttk.Label(tab, text="Префікс").grid(row=6, column=0, sticky=tk.W, pady=3)
    prefix_row = ttk.Frame(tab)
    prefix_row.grid(row=6, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=3)
    app.pv_prefix_var = tk.StringVar(value=DEFAULT_PREFIX)
    ttk.Entry(prefix_row, textvariable=app.pv_prefix_var, width=20).pack(side=tk.LEFT)
    app.pv_prefix_hint = ttk.Label(prefix_row, text="", style="Hint.TLabel")
    app.pv_prefix_hint.pack(side=tk.LEFT, padx=(10, 0))

    btn_row = ttk.Frame(tab)
    btn_row.grid(row=7, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))
    app.btn_start_preview = ttk.Button(
        btn_row, text="Створити прев'ю", style="Accent.TButton", command=app._start_preview,
    )
    app.btn_start_preview.pack(side=tk.LEFT)
    ttk.Button(
        btn_row, text="Відкрити папку",
        command=lambda: app._open_path(Path(app.pv_out_var.get())),
    ).pack(side=tk.LEFT, padx=(8, 0))
    ttk.Label(btn_row, text=f"{PREVIEW_W}×{PREVIEW_H} · {PREVIEW_FPS} fps", style="Hint.TLabel").pack(
        side=tk.RIGHT
    )

    app.pv_raw_var.trace_add("write", lambda *_: app._refresh_preview_stats())
    app.pv_batches_var.trace_add("write", lambda *_: app._update_batch_hint())
    app.pv_prefix_var.trace_add("write", lambda *_: app._update_batch_hint())
