"""Діалогове вікно підбору довжини кліпу (за BPM або під довжину музики)."""

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from core.paths import parse_timecode
from ui.models import MontageForm


def open_bpm_calculator(
    root: tk.Tk,
    form: MontageForm,
    get_duration_fn: Callable[[str], float | None],
) -> None:
    win = tk.Toplevel(root)
    win.title("Підбір довжини кліпу")
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    frame = ttk.Frame(win, padding=14)
    frame.pack(fill=tk.BOTH, expand=True)

    # Блок 1: за BPM треку
    ttk.Label(frame, text="За темпом музики (BPM)", style="Title.TLabel").grid(
        row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 6)
    )
    ttk.Label(frame, text="BPM треку").grid(row=1, column=0, sticky=tk.W, pady=3)
    bpm_var = tk.StringVar(value="120")
    ent_bpm = ttk.Entry(frame, textvariable=bpm_var, width=8)
    ent_bpm.grid(row=1, column=1, sticky=tk.W, padx=(8, 12), pady=3)

    ttk.Label(frame, text="Ударів на кліп").grid(row=1, column=2, sticky=tk.W, pady=3)
    beats_var = tk.StringVar(value="4")
    beats_combo = ttk.Combobox(
        frame, textvariable=beats_var, state="readonly",
        values=["2", "4", "6", "8", "12", "16"], width=6,
    )
    beats_combo.grid(row=1, column=3, sticky=tk.W, padx=(8, 0), pady=3)

    bpm_result_lbl = ttk.Label(frame, text="", style="Hint.TLabel")
    bpm_result_lbl.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(4, 2))
    computed_bpm_dur = [0.0]

    def _recalc_bpm(*_) -> None:
        try:
            bpm = float(bpm_var.get().strip().replace(",", "."))
            beats = int(beats_var.get())
            if bpm <= 0:
                raise ValueError
            dur = 60.0 * beats / bpm
            computed_bpm_dur[0] = dur
            bpm_result_lbl.config(text=f"→ {dur:.2f} с на кліп  (4 удари = 1 такт, 8 = 2 такти)")
            btn_apply_bpm.config(state=tk.NORMAL)
        except ValueError:
            computed_bpm_dur[0] = 0.0
            bpm_result_lbl.config(text="Введіть коректний BPM (наприклад 128)")
            btn_apply_bpm.config(state=tk.DISABLED)

    def _apply_bpm() -> None:
        if computed_bpm_dur[0] > 0:
            form.clip_dur_var.set(f"{computed_bpm_dur[0]:.2f}")
            win.destroy()

    btn_apply_bpm = ttk.Button(frame, text="Застосувати", style="Accent.TButton", command=_apply_bpm)
    btn_apply_bpm.grid(row=2, column=3, sticky=tk.E, pady=(4, 2))
    bpm_var.trace_add("write", _recalc_bpm)
    beats_combo.bind("<<ComboboxSelected>>", _recalc_bpm)
    _recalc_bpm()

    # Блок 2: підігнати під довжину музики
    ttk.Separator(frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=4, sticky=tk.EW, pady=10)
    ttk.Label(frame, text="Під довжину музики", style="Title.TLabel").grid(
        row=4, column=0, columnspan=4, sticky=tk.W, pady=(0, 6)
    )

    music_dur = get_duration_fn(form.music_file_var.get().strip())
    try:
        m_start = max(0.0, parse_timecode(form.music_start_var.get()))
    except ValueError:
        m_start = 0.0
    clip_cnt = form.last_clip_count or form.last_folder_count
    fit_dur = 0.0

    if form.use_music.get() and music_dur is not None and clip_cnt > 0:
        avail = max(0.0, music_dur - m_start)
        if avail > 0.5:
            fit_dur = avail / clip_cnt
            fit_text = f"Трек {avail:.1f} с ÷ {clip_cnt} кліпів → {fit_dur:.2f} с на кліп"
        else:
            fit_text = "Занадто короткий залишок треку."
    else:
        fit_text = "Оберіть музику та папки/список кліпів, щоб розрахувати."

    ttk.Label(frame, text=fit_text, style="Hint.TLabel").grid(
        row=5, column=0, columnspan=3, sticky=tk.W, pady=2
    )

    def _apply_fit() -> None:
        if fit_dur >= 0.2:
            form.clip_dur_var.set(f"{fit_dur:.2f}")
            win.destroy()

    ttk.Button(
        frame, text="Застосувати", command=_apply_fit,
        state=tk.NORMAL if fit_dur >= 0.2 else tk.DISABLED,
    ).grid(row=5, column=3, sticky=tk.E, pady=2)

    ent_bpm.focus_set()
    ent_bpm.select_range(0, tk.END)
    win.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() - win.winfo_width()) // 2
    y = root.winfo_y() + (root.winfo_height() - win.winfo_height()) // 2
    win.geometry(f"+{max(0, x)}+{max(0, y)}")
