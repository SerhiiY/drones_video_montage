"""Невеликі повторно використовувані віджети та сітка вирівнювання UI."""

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import ttk

from ui.dialogs.folders_dialog import open_folders_dialog

LABEL_COL_MINSIZE = 152


def configure_form_grid(frame: ttk.Frame) -> None:
    """Єдина ширина лівої колонки підписів для охайного вирівнювання всіх полів."""
    frame.columnconfigure(0, minsize=LABEL_COL_MINSIZE)
    frame.columnconfigure(1, weight=1)


def build_raw_dirs_row(
    root: tk.Tk,
    parent: ttk.Frame,
    row: int,
    label_text: str,
    raw_var: tk.StringVar,
    on_change: Callable[[], None] | None = None,
) -> None:
    """Рядок вибору однієї або кількох папок з відео (через ';')."""
    ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky=tk.W, pady=3)
    dir_row = ttk.Frame(parent)
    dir_row.grid(row=row, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=3)
    dir_row.columnconfigure(0, weight=1)

    ttk.Entry(dir_row, textvariable=raw_var).grid(row=0, column=0, sticky=tk.EW)
    ttk.Button(
        dir_row,
        text="Вибір папок",
        command=lambda: open_folders_dialog(
            root, raw_var, f"Вибір папок — {label_text}", on_change=on_change,
        ),
    ).grid(row=0, column=1, padx=(6, 0))


def build_file_list_row(
    parent: ttk.Frame,
    row: int,
    label_text: str,
    list_var: tk.StringVar,
    on_browse: Callable[[], None],
    on_open: Callable[[Path], None],
) -> None:
    """Рядок вибору та відкриття файлу списку кліпів / таймкодів."""
    ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky=tk.W, pady=3)
    list_row = ttk.Frame(parent)
    list_row.grid(row=row, column=1, columnspan=2, sticky=tk.EW, padx=(10, 0), pady=3)
    list_row.columnconfigure(0, weight=1)

    ttk.Entry(list_row, textvariable=list_var).grid(row=0, column=0, sticky=tk.EW)
    ttk.Button(list_row, text="Огляд...", command=on_browse).grid(row=0, column=1, padx=(6, 0))
    ttk.Button(
        list_row, text="Відкрити", command=lambda: on_open(Path(list_var.get()))
    ).grid(row=0, column=2, padx=(6, 0))
