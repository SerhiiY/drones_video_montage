"""Вкладка «ШІ → 2. Промпт»: параметри → текст промпту → дії."""

import tkinter as tk
from tkinter import scrolledtext, ttk

from ui.tabs.widgets import LABEL_COL_MINSIZE


def build_prompt_tab(app, tab: ttk.Frame) -> None:
    tab.columnconfigure(0, weight=1)
    tab.rowconfigure(3, weight=1)

    top = ttk.Frame(tab)
    top.grid(row=0, column=0, sticky=tk.EW)
    top.columnconfigure(0, minsize=LABEL_COL_MINSIZE)
    top.columnconfigure(3, weight=1)

    ttk.Label(top, text="Довжина ролика (с)").grid(row=0, column=0, sticky=tk.W, pady=3)
    app.pr_target_dur_var = tk.StringVar(value="90")
    ttk.Entry(top, textvariable=app.pr_target_dur_var, width=7).grid(
        row=0, column=1, sticky=tk.W, padx=(10, 16), pady=3
    )

    ttk.Label(top, text="Режим").grid(row=0, column=2, sticky=tk.W, pady=3)
    app.pr_mode_var = tk.StringVar(value="end")
    mode_combo = ttk.Combobox(
        top,
        textvariable=app.pr_mode_var,
        state="readonly",
        values=[
            "end — кінцівка ролика (рекомендується для БПЛА)",
            "time — точний таймкод у кадрі",
        ],
    )
    mode_combo.current(0)
    mode_combo.grid(row=0, column=3, sticky=tk.EW, padx=(8, 0), pady=3)
    app.pr_mode_combo = mode_combo

    ttk.Label(top, text="Побажання").grid(row=1, column=0, sticky=tk.W, pady=3)
    app.pr_extra_var = tk.StringVar(
        value="Різноманіття за типами цілей, днем/ніччю та ракурсами. Без порожніх прольотів і сильних перешкод."
    )
    ttk.Entry(top, textvariable=app.pr_extra_var).grid(
        row=1, column=1, columnspan=3, sticky=tk.EW, padx=(10, 0), pady=3
    )

    ttk.Separator(tab, orient=tk.HORIZONTAL).grid(row=1, column=0, sticky=tk.EW, pady=7)

    app.pr_calc_label = ttk.Label(tab, text="", style="Hint.TLabel", justify=tk.LEFT)
    app.pr_calc_label.grid(row=2, column=0, sticky=tk.W, pady=(0, 6))

    app.pr_text = scrolledtext.ScrolledText(tab, height=10, font=("Segoe UI", 9), wrap=tk.WORD)
    app.pr_text.grid(row=3, column=0, sticky=tk.NSEW, pady=(0, 8))

    btn_row = ttk.Frame(tab)
    btn_row.grid(row=4, column=0, sticky=tk.EW)
    ttk.Button(
        btn_row, text="Копіювати промпт", style="Accent.TButton", command=app._copy_prompt,
    ).pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Оновити", command=app._refresh_prompt).pack(side=tk.LEFT, padx=(8, 0))
    ttk.Button(btn_row, text="Зберегти .txt", command=app._save_prompt_file).pack(side=tk.LEFT, padx=(6, 0))

    app.pr_target_dur_var.trace_add("write", lambda *_: app._refresh_prompt())
    app.pr_extra_var.trace_add("write", lambda *_: app._refresh_prompt())
    mode_combo.bind("<<ComboboxSelected>>", lambda *_: app._refresh_prompt())
