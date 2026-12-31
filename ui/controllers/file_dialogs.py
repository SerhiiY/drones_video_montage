"""Діалоги вибору файлів (інтро, аутро, музика, логотип, список, вивід) та відкриття шляхів."""

import os
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from core.config import (
    DEFAULT_MANUAL_LIST,
    DEFAULT_MANUAL_OUTPUT,
    DEFAULT_OUTPUT_NAME,
    TIMECODES_DIR,
)
from core.paths import ensure_named_file_in_dir, is_path_within, list_files_in_dir
from core.timecode_generator import HEADER
from ui.models import LogoConfig, MontageForm, default_logo_position, sync_form_logo_display

_VIDEO_TYPES = [("Відео", "*.mp4 *.mov *.mkv *.avi *.ts *.m4v *.webm"), ("Усі файли", "*.*")]
_AUDIO_TYPES = [("Аудіо", "*.mp3 *.wav *.m4a *.aac *.flac *.ogg"), ("Усі файли", "*.*")]
_IMAGE_TYPES = [("Зображення", "*.png *.webp *.jpg *.jpeg *.bmp"), ("Усі файли", "*.*")]
_TXT_TYPES = [("Текстові файли", "*.txt"), ("Усі файли", "*.*")]


def refresh_timecodes_list(form: MontageForm) -> None:
    TIMECODES_DIR.mkdir(parents=True, exist_ok=True)
    combo = form.timecodes_combo
    if combo is None:
        return
    files = list_files_in_dir(TIMECODES_DIR, ".txt")
    names = [p.name for p in files]
    combo["values"] = names

    current_raw = form.list_var.get().strip()
    if not current_raw:
        combo.set("")
        return
    current_path = Path(current_raw)
    if is_path_within(current_path, TIMECODES_DIR) and current_path.name in names:
        combo.set(current_path.name)
    else:
        combo.set(current_path.name)


def select_form_timecode(app, form: MontageForm, filename: str) -> None:
    name = filename.strip()
    if not name:
        return
    try:
        path = ensure_named_file_in_dir(name, TIMECODES_DIR, ".txt")
    except ValueError as err:
        messagebox.showerror("Некоректна назва", str(err))
        refresh_timecodes_list(form)
        return
    form.list_var.set(str(path))
    refresh_timecodes_list(form)
    app._refresh_form_stats(form)


def create_form_timecode(app, form: MontageForm) -> None:
    TIMECODES_DIR.mkdir(parents=True, exist_ok=True)
    raw_name = simpledialog.askstring(
        "Новий файл таймкодів",
        f"Введіть назву файлу таймкодів (збережеться у {TIMECODES_DIR.name}/):",
        parent=app.root,
    )
    if raw_name is None:
        return
    try:
        target = ensure_named_file_in_dir(raw_name, TIMECODES_DIR, ".txt")
    except ValueError as err:
        messagebox.showerror("Некоректна назва", str(err))
        return

    if not target.exists():
        try:
            target.write_text(HEADER, encoding="utf-8")
        except Exception as err:
            messagebox.showerror("Помилка створення", f"Не вдалося створити файл:\n{err}")
            return

    form.list_var.set(str(target))
    refresh_timecodes_list(form)
    app._refresh_form_stats(form)
    app.status_var.set(f"Обрано файл таймкодів: {TIMECODES_DIR.name}/{target.name}")
    app._append_log(f"[ТАЙМКОДИ] Файл таймкодів готовий: {target}")


def browse_pv_out(app) -> None:
    d = filedialog.askdirectory(title="Оберіть папку для збереження прев'ю")
    if d:
        app.pv_out_var.set(d)


def browse_form_list(app, form: MontageForm) -> None:
    TIMECODES_DIR.mkdir(parents=True, exist_ok=True)
    if form.is_manual:
        f = filedialog.asksaveasfilename(
            title=f"Оберіть або задайте файл таймкодів ({TIMECODES_DIR.name}/)",
            defaultextension=".txt",
            initialdir=str(TIMECODES_DIR),
            initialfile=Path(form.list_var.get() or DEFAULT_MANUAL_LIST).name,
            filetypes=_TXT_TYPES,
            confirmoverwrite=False,
        )
    else:
        f = filedialog.askopenfilename(
            title=f"Оберіть файл зі списком кліпів ({TIMECODES_DIR.name}/)",
            initialdir=str(TIMECODES_DIR),
            filetypes=_TXT_TYPES,
        )
    if not f:
        return
    picked = Path(f)
    if not is_path_within(picked, TIMECODES_DIR):
        messagebox.showerror(
            "Неприпустима папка",
            f"Файли таймкодів дозволено обирати та зберігати лише в папці:\n{TIMECODES_DIR}",
        )
        return
    form.list_var.set(str(picked.resolve()))
    refresh_timecodes_list(form)
    app._refresh_form_stats(form)


def browse_intro(app, form: MontageForm) -> None:
    f = filedialog.askopenfilename(title="Оберіть файл інтро", filetypes=_VIDEO_TYPES)
    if f and form.lbl_intro_info:
        form.intro_file_var.set(f)
        app._probe_media_duration(Path(f), form.lbl_intro_info, form.intro_dur_var, form)


def browse_outro(app, form: MontageForm) -> None:
    f = filedialog.askopenfilename(title="Оберіть файл аутро", filetypes=_VIDEO_TYPES)
    if f and form.lbl_outro_info:
        form.outro_file_var.set(f)
        app._probe_media_duration(Path(f), form.lbl_outro_info, form.outro_dur_var, form)


def browse_music(app, form: MontageForm) -> None:
    f = filedialog.askopenfilename(title="Оберіть музичний трек", filetypes=_AUDIO_TYPES)
    if f and form.lbl_music_info:
        form.music_file_var.set(f)
        app._probe_media_duration(Path(f), form.lbl_music_info, None, form)


def browse_logo(app, form: MontageForm) -> None:
    files = filedialog.askopenfilenames(
        title="Оберіть один або кілька файлів логотипів (PNG/JPG/WebP)",
        filetypes=_IMAGE_TYPES,
    )
    if not files:
        return
    if len(files) == 1 and len(form.logos) == 1:
        form.logos[0].file = files[0]
    else:
        form.logos = [
            LogoConfig(file=f, x=x, y=y)
            for idx, f in enumerate(files)
            for x, y in (default_logo_position(idx),)
        ]
    sync_form_logo_display(form)
    form.use_logo.set(True)
    app._toggle_media_fields(form)


def browse_form_output(form: MontageForm) -> None:
    default_name = DEFAULT_MANUAL_OUTPUT if form.is_manual else DEFAULT_OUTPUT_NAME
    f = filedialog.asksaveasfilename(
        title="Зберегти підсумкове відео як...",
        defaultextension=".mp4",
        initialfile=Path(form.output_var.get() or default_name).name,
        filetypes=[("MP4 відео", "*.mp4"), ("Усі файли", "*.*")],
    )
    if f:
        form.output_var.set(f)


def open_path(path: Path) -> None:
    if not path.exists():
        messagebox.showwarning("Не знайдено", f"Шлях ще не існує:\n{path}")
        return
    os.startfile(str(path))
