"""Панелі керування у вікні логотипів: список шарів, повзунки, вирівнювання, кнопки."""

import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass
from tkinter import ttk


@dataclass
class LogoControlsWidgets:
    """Посилання на віджети керування для оновлення стану при зміні вибору."""

    listbox: tk.Listbox
    scale_slider: ttk.Scale
    opacity_slider: ttk.Scale
    btn_replace: ttk.Button
    btn_remove: ttk.Button
    btn_up: ttk.Button
    btn_down: ttk.Button
    snap_buttons: list[ttk.Button]


def build_logo_controls(
    parent: ttk.Frame,
    *,
    scale_var: tk.DoubleVar,
    opacity_var: tk.DoubleVar,
    scale_lbl_var: tk.StringVar,
    opacity_lbl_var: tk.StringVar,
    coords_var: tk.StringVar,
    on_select_list: Callable[[], None],
    on_add_files: Callable[[], None],
    on_replace_file: Callable[[], None],
    on_remove: Callable[[], None],
    on_move_up: Callable[[], None],
    on_move_down: Callable[[], None],
    on_render: Callable[..., None],
    on_snap: Callable[[str], None],
    on_reload_bg: Callable[[], None],
    on_apply: Callable[[], None],
    on_cancel: Callable[[], None],
) -> LogoControlsWidgets:
    # Панель списку логотипів на екрані
    list_box = ttk.Frame(parent)
    list_box.pack(fill=tk.X, pady=(10, 6))
    list_box.columnconfigure(0, weight=1)

    list_wrap = ttk.Frame(list_box)
    list_wrap.grid(row=0, column=0, sticky=tk.NSEW, padx=(0, 8))
    list_wrap.columnconfigure(0, weight=1)

    listbox = tk.Listbox(
        list_wrap,
        height=4,
        exportselection=False,
        activestyle="none",
        selectmode=tk.SINGLE,
    )
    listbox.grid(row=0, column=0, sticky=tk.NSEW)
    sb = ttk.Scrollbar(list_wrap, orient=tk.VERTICAL, command=listbox.yview)
    sb.grid(row=0, column=1, sticky=tk.NS)
    listbox.config(yscrollcommand=sb.set)
    listbox.bind("<<ListboxSelect>>", lambda _e: on_select_list())

    btn_col = ttk.Frame(list_box)
    btn_col.grid(row=0, column=1, sticky=tk.NS)

    row1 = ttk.Frame(btn_col)
    row1.pack(fill=tk.X, pady=(0, 4))
    ttk.Button(row1, text="+ Додати...", style="Small.TButton", command=on_add_files).pack(
        side=tk.LEFT, padx=(0, 4)
    )
    btn_replace = ttk.Button(
        row1, text="Замінити...", style="Small.TButton", command=on_replace_file
    )
    btn_replace.pack(side=tk.LEFT, padx=(0, 4))
    btn_remove = ttk.Button(row1, text="Видалити", style="Small.TButton", command=on_remove)
    btn_remove.pack(side=tk.LEFT)

    row2 = ttk.Frame(btn_col)
    row2.pack(fill=tk.X)
    ttk.Label(row2, text="Порядок шару:", style="Hint.TLabel").pack(side=tk.LEFT, padx=(0, 6))
    btn_up = ttk.Button(row2, text="▲ Нижче", style="Small.TButton", command=on_move_up)
    btn_up.pack(side=tk.LEFT, padx=(0, 4))
    btn_down = ttk.Button(row2, text="▼ Вище", style="Small.TButton", command=on_move_down)
    btn_down.pack(side=tk.LEFT)

    # Повзунки розміру та прозорості для вибраного логотипу
    ctrl = ttk.Frame(parent)
    ctrl.pack(fill=tk.X, pady=(4, 6))
    ctrl.columnconfigure(1, weight=1)
    ctrl.columnconfigure(4, weight=1)

    ttk.Label(ctrl, text="Розмір").grid(row=0, column=0, sticky=tk.W, padx=(0, 6))
    scale_slider = ttk.Scale(ctrl, from_=2.0, to=60.0, variable=scale_var, command=on_render)
    scale_slider.grid(row=0, column=1, sticky=tk.EW)
    ttk.Label(ctrl, textvariable=scale_lbl_var, width=14).grid(
        row=0, column=2, sticky=tk.W, padx=(6, 16)
    )

    ttk.Label(ctrl, text="Прозорість").grid(row=0, column=3, sticky=tk.W, padx=(0, 6))
    opacity_slider = ttk.Scale(ctrl, from_=10.0, to=100.0, variable=opacity_var, command=on_render)
    opacity_slider.grid(row=0, column=4, sticky=tk.EW)
    ttk.Label(ctrl, textvariable=opacity_lbl_var, width=6).grid(
        row=0, column=5, sticky=tk.W, padx=(6, 0)
    )

    # Кнопки швидкого вирівнювання
    snap_row = ttk.Frame(parent)
    snap_row.pack(fill=tk.X, pady=(2, 8))
    ttk.Label(snap_row, text="Швидко:", style="Hint.TLabel").pack(side=tk.LEFT, padx=(0, 8))
    snap_buttons: list[ttk.Button] = []
    for text, code in (
        ("↖ Верх-ліво", "tl"),
        ("↗ Верх-право", "tr"),
        ("← Центр-ліво", "ml"),
        ("→ Центр-право", "mr"),
        ("↙ Низ-ліво", "bl"),
        ("↘ Низ-право", "br"),
        ("◎ Центр", "center"),
    ):
        btn = ttk.Button(
            snap_row, text=text, style="Small.TButton",
            command=lambda c=code: on_snap(c),
        )
        btn.pack(side=tk.LEFT, padx=(0, 5))
        snap_buttons.append(btn)

    # Нижня панель дій
    bottom = ttk.Frame(parent)
    bottom.pack(fill=tk.X, pady=(4, 0))
    ttk.Button(bottom, text="Кадр з відео", command=on_reload_bg).pack(side=tk.LEFT)
    ttk.Label(bottom, textvariable=coords_var, style="Hint.TLabel").pack(
        side=tk.LEFT, padx=(12, 0)
    )
    ttk.Button(bottom, text="Скасувати", command=on_cancel).pack(side=tk.RIGHT, padx=(6, 0))
    ttk.Button(bottom, text="Застосувати", style="Accent.TButton", command=on_apply).pack(
        side=tk.RIGHT
    )

    return LogoControlsWidgets(
        listbox=listbox,
        scale_slider=scale_slider,
        opacity_slider=opacity_slider,
        btn_replace=btn_replace,
        btn_remove=btn_remove,
        btn_up=btn_up,
        btn_down=btn_down,
        snap_buttons=snap_buttons,
    )
