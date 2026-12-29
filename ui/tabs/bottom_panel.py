"""Нижня панель інтерфейсу: статус, прогрес-бар, кнопка «Зупинити» та журнал."""

import tkinter as tk
from tkinter import scrolledtext, ttk


def build_bottom_panel(app, parent: ttk.Frame) -> None:
    ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(10, 6))

    prog_row = ttk.Frame(parent)
    prog_row.pack(fill=tk.X, pady=(0, 6))
    prog_row.columnconfigure(0, weight=1)

    app.status_var = tk.StringVar(value="Готово до роботи.")
    ttk.Label(prog_row, textvariable=app.status_var).grid(
        row=0, column=0, sticky=tk.W, pady=(0, 3)
    )
    app.btn_cancel = ttk.Button(
        prog_row,
        text="Зупинити",
        state=tk.DISABLED,
        command=app._cancel_job,
    )
    app.btn_cancel.grid(row=0, column=1, rowspan=2, padx=(10, 0), sticky=tk.E)

    app.progress = ttk.Progressbar(prog_row, mode="determinate", maximum=100)
    app.progress.grid(row=1, column=0, sticky=tk.EW)

    log_header = ttk.Frame(parent)
    log_header.pack(fill=tk.X)
    ttk.Label(log_header, text="Журнал", style="Hint.TLabel").pack(side=tk.LEFT)
    ttk.Button(
        log_header,
        text="Очистити",
        style="Small.TButton",
        command=app._clear_log,
    ).pack(side=tk.RIGHT)
    app.btn_toggle_log = ttk.Button(
        log_header,
        text="Згорнути",
        style="Small.TButton",
        command=app._toggle_log,
    )
    app.btn_toggle_log.pack(side=tk.RIGHT, padx=(0, 6))

    app.log_box = scrolledtext.ScrolledText(
        parent,
        height=7,
        font=("Consolas", 9),
        state=tk.DISABLED,
        wrap=tk.WORD,
    )
    app.log_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
