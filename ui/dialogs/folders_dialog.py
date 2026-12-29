"""Діалогове вікно вибору однієї або кількох папок з відео."""

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, ttk

from core.config import DEFAULT_RAW_DIR
from core.paths import format_raw_dirs, parse_raw_dirs


def open_folders_dialog(
    root: tk.Tk,
    raw_var: tk.StringVar,
    title: str,
    on_change: Callable[[], None] | None = None,
) -> None:
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("560x290")
    win.minsize(440, 220)
    win.transient(root)
    win.grab_set()

    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(1, weight=1)

    ttk.Label(
        frame,
        text="Додайте одну або кілька папок з відео:",
        style="Hint.TLabel",
    ).grid(row=0, column=0, sticky=tk.W, pady=(0, 6))

    list_wrap = ttk.Frame(frame)
    list_wrap.grid(row=1, column=0, sticky=tk.NSEW, pady=(0, 10))
    list_wrap.columnconfigure(0, weight=1)
    list_wrap.rowconfigure(0, weight=1)

    lb = tk.Listbox(list_wrap, font=("Segoe UI", 9), selectmode=tk.EXTENDED)
    lb.grid(row=0, column=0, sticky=tk.NSEW)
    sb = ttk.Scrollbar(list_wrap, orient=tk.VERTICAL, command=lb.yview)
    sb.grid(row=0, column=1, sticky=tk.NS)
    lb.config(yscrollcommand=sb.set)

    dirs = parse_raw_dirs(raw_var.get())

    def _sync_lb() -> None:
        lb.delete(0, tk.END)
        for p in dirs:
            suffix = "" if (p.exists() and p.is_dir()) else "  [не знайдено]"
            lb.insert(tk.END, f"{p}{suffix}")

    def _apply() -> None:
        raw_var.set(format_raw_dirs(dirs))
        if on_change:
            on_change()

    def _initial_dir() -> str | None:
        for p in reversed(dirs):
            if p.exists() and p.is_dir():
                return str(p.parent if p.parent.exists() else p)
            if p.parent.exists() and p.parent.is_dir():
                return str(p.parent)
        return None

    def _add() -> None:
        d = filedialog.askdirectory(
            title="Оберіть папку з відео",
            initialdir=_initial_dir(),
            parent=win,
        )
        if not d:
            return
        if len(dirs) == 1 and str(dirs[0]) == DEFAULT_RAW_DIR and not dirs[0].exists():
            dirs.clear()
        new_p = Path(d)
        keys = {str(p).replace("\\", "/").rstrip("/").lower() for p in dirs}
        if str(new_p).replace("\\", "/").rstrip("/").lower() not in keys:
            dirs.append(new_p)
            _sync_lb()
            _apply()

    def _remove_selected() -> None:
        sel = list(lb.curselection())
        if not sel:
            return
        for idx in reversed(sel):
            dirs.pop(idx)
        _sync_lb()
        _apply()

    def _clear_all() -> None:
        if dirs:
            dirs.clear()
            _sync_lb()
            _apply()

    _sync_lb()

    btns = ttk.Frame(frame)
    btns.grid(row=2, column=0, sticky=tk.EW)
    ttk.Button(btns, text="+ Додати папку", command=_add).pack(side=tk.LEFT)
    ttk.Button(btns, text="Видалити", command=_remove_selected).pack(
        side=tk.LEFT, padx=(6, 0)
    )
    ttk.Button(btns, text="Очистити", command=_clear_all).pack(
        side=tk.LEFT, padx=(6, 0)
    )
    ttk.Button(btns, text="Готово", style="Accent.TButton", command=win.destroy).pack(
        side=tk.RIGHT
    )

    lb.bind("<Delete>", lambda *_: _remove_selected())

    win.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() - win.winfo_width()) // 2
    y = root.winfo_y() + (root.winfo_height() - win.winfo_height()) // 2
    win.geometry(f"+{max(0, x)}+{max(0, y)}")
