"""Панелі керування у вікні логотипу: повзунки, швидке вирівнювання, кнопки."""

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk


def build_logo_controls(
    parent: ttk.Frame,
    *,
    scale_var: tk.DoubleVar,
    opacity_var: tk.DoubleVar,
    scale_lbl_var: tk.StringVar,
    opacity_lbl_var: tk.StringVar,
    coords_var: tk.StringVar,
    file_lbl_var: tk.StringVar,
    on_render: Callable[..., None],
    on_snap: Callable[[str], None],
    on_change_file: Callable[[], None],
    on_reload_bg: Callable[[], None],
    on_apply: Callable[[], None],
    on_cancel: Callable[[], None],
) -> None:
    # Повзунки розміру та прозорості
    ctrl = ttk.Frame(parent)
    ctrl.pack(fill=tk.X, pady=(10, 6))
    ctrl.columnconfigure(1, weight=1)
    ctrl.columnconfigure(4, weight=1)

    ttk.Label(ctrl, text="Розмір").grid(row=0, column=0, sticky=tk.W, padx=(0, 6))
    ttk.Scale(ctrl, from_=3.0, to=50.0, variable=scale_var, command=on_render).grid(
        row=0, column=1, sticky=tk.EW
    )
    ttk.Label(ctrl, textvariable=scale_lbl_var, width=14).grid(
        row=0, column=2, sticky=tk.W, padx=(6, 16)
    )

    ttk.Label(ctrl, text="Прозорість").grid(row=0, column=3, sticky=tk.W, padx=(0, 6))
    ttk.Scale(ctrl, from_=10.0, to=100.0, variable=opacity_var, command=on_render).grid(
        row=0, column=4, sticky=tk.EW
    )
    ttk.Label(ctrl, textvariable=opacity_lbl_var, width=6).grid(
        row=0, column=5, sticky=tk.W, padx=(6, 0)
    )

    # Кнопки швидкого вирівнювання
    snap_row = ttk.Frame(parent)
    snap_row.pack(fill=tk.X, pady=(2, 8))
    ttk.Label(snap_row, text="Швидко:", style="Hint.TLabel").pack(side=tk.LEFT, padx=(0, 8))
    for text, code in (
        ("↖ Верх-ліво", "tl"),
        ("↗ Верх-право", "tr"),
        ("↙ Низ-ліво", "bl"),
        ("↘ Низ-право", "br"),
        ("◎ Центр", "center"),
    ):
        ttk.Button(
            snap_row, text=text, style="Small.TButton",
            command=lambda c=code: on_snap(c),
        ).pack(side=tk.LEFT, padx=(0, 5))
    ttk.Label(snap_row, textvariable=coords_var, style="Hint.TLabel").pack(side=tk.RIGHT)

    # Нижня панель дій
    bottom = ttk.Frame(parent)
    bottom.pack(fill=tk.X, pady=(4, 0))
    ttk.Button(bottom, text="Змінити файл...", command=on_change_file).pack(side=tk.LEFT)
    ttk.Button(bottom, text="Кадр з відео", command=on_reload_bg).pack(side=tk.LEFT, padx=(6, 0))
    ttk.Label(bottom, textvariable=file_lbl_var, style="Hint.TLabel").pack(
        side=tk.LEFT, padx=(10, 0)
    )
    ttk.Button(bottom, text="Скасувати", command=on_cancel).pack(side=tk.RIGHT, padx=(6, 0))
    ttk.Button(bottom, text="Застосувати", style="Accent.TButton", command=on_apply).pack(
        side=tk.RIGHT
    )
