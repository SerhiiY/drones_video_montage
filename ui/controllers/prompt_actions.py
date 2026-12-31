"""Дії вкладки «Промпт» та генерація файлу таймкодів у ручному режимі."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from core.config import DEFAULT_CLIP_DUR, DEFAULT_MANUAL_LIST, TIMECODES_DIR
from core.paths import is_path_within, parse_timecode
from core.timecode_generator import generate_timecodes_list
from ui.controllers.job_validators import validate_raw_dirs
from ui.models import MontageForm
from ui.prompt_builder import build_ai_prompt


def _safe_tc(var: tk.StringVar, default: float, lo: float) -> float:
    try:
        return max(lo, parse_timecode(var.get()))
    except ValueError:
        return default


def refresh_prompt(app) -> None:
    form = app.ai_form
    try:
        target_dur = max(10.0, parse_timecode(app.pr_target_dur_var.get()))
    except ValueError:
        app.pr_calc_label.config(text="Введіть коректну довжину ролика (у секундах).")
        return

    try:
        num_batches = max(1, int(app.pv_batches_var.get()))
    except ValueError:
        num_batches = 1

    calc_summary, prompt_text = build_ai_prompt(
        target_dur=target_dur,
        clip_dur=_safe_tc(form.clip_dur_var, DEFAULT_CLIP_DUR, 0.5),
        trim_end=_safe_tc(form.trim_end_var, 0.0, 0.0),
        intro_dur=_safe_tc(form.intro_dur_var, 0.0, 0.0) if form.use_intro.get() else 0.0,
        outro_dur=_safe_tc(form.outro_dur_var, 0.0, 0.0) if form.use_outro.get() else 0.0,
        num_batches=num_batches,
        is_end_mode=(app.pr_mode_combo.current() == 0),
        extra=app.pr_extra_var.get().strip(),
    )
    app.pr_calc_label.config(text=calc_summary)
    app.pr_text.delete("1.0", tk.END)
    app.pr_text.insert("1.0", prompt_text)


def copy_prompt(app) -> None:
    text = app.pr_text.get("1.0", tk.END).strip()
    if not text:
        return
    app.root.clipboard_clear()
    app.root.clipboard_append(text)
    app.status_var.set("Промпт скопійовано в буфер обміну.")


def save_prompt_file(app) -> None:
    f = filedialog.asksaveasfilename(
        title="Зберегти промпт як...",
        defaultextension=".txt",
        initialfile="prompt_for_ai.txt",
        filetypes=[("Текстові файли", "*.txt"), ("Усі файли", "*.*")],
    )
    if f:
        Path(f).write_text(app.pr_text.get("1.0", tk.END).strip(), encoding="utf-8")
        app.status_var.set(f"Промпт збережено: {Path(f).name}")


def generate_manual_timecodes(app, form: MontageForm) -> None:
    try:
        raw_dirs = validate_raw_dirs(form.raw_var.get(), "Папки з відео")
    except ValueError as err:
        messagebox.showerror("Перевірте папки", str(err))
        return

    TIMECODES_DIR.mkdir(parents=True, exist_ok=True)
    list_raw = form.list_var.get().strip()
    if not list_raw:
        list_path = TIMECODES_DIR / DEFAULT_MANUAL_LIST
        form.list_var.set(str(list_path))
    else:
        list_path = Path(list_raw)

    if not is_path_within(list_path, TIMECODES_DIR):
        messagebox.showerror(
            "Неприпустима папка",
            f"Файли таймкодів дозволено зберігати лише в папці:\n{TIMECODES_DIR}",
        )
        return

    append_only_new = False
    if list_path.exists() and list_path.is_file():
        choice = messagebox.askyesnocancel(
            "Файл таймкодів уже існує",
            f"Файл уже існує:\n{list_path}\n\n"
            "Так — перезаписати список заново\n"
            "Ні — дописати лише нові відео (зберігши ручні правки)\n"
            "Скасувати — нічого не змінювати",
        )
        if choice is None:
            return
        append_only_new = not choice

    recursive = bool(form.recursive_var.get()) if form.recursive_var else False
    randomize = bool(form.randomize_var.get()) if form.randomize_var else False

    try:
        added, total = generate_timecodes_list(
            raw_dir=raw_dirs, output_list=list_path,
            recursive=recursive, randomize=randomize, append_only_new=append_only_new,
        )
    except Exception as err:
        messagebox.showerror("Помилка генерації", str(err))
        return

    app._refresh_timecodes_list(form)
    app._refresh_form_stats(form)
    mode_note = " (у випадковому порядку)" if randomize else ""
    msg = (
        f"Додано нових відео: {added} (усього в списку: {total}){mode_note}."
        if append_only_new
        else f"Створено файл таймкодів: {total} кліп(ів){mode_note}."
    )
    app.status_var.set(f"{msg} Натисніть «Відкрити», щоб підправити вручну.")
    app._append_log(f"[ТАЙМКОДИ] {msg} -> {list_path}")
