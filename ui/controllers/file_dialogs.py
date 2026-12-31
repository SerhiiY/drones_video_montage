"""Діалоги вибору файлів (інтро, аутро, музика, логотип, список, вивід) та відкриття шляхів."""

import os
from pathlib import Path
from tkinter import filedialog, messagebox

from core.config import DEFAULT_MANUAL_LIST, DEFAULT_MANUAL_OUTPUT, DEFAULT_OUTPUT_NAME
from ui.models import LogoConfig, MontageForm, default_logo_position, sync_form_logo_display

_VIDEO_TYPES = [("Відео", "*.mp4 *.mov *.mkv *.avi *.ts *.m4v *.webm"), ("Усі файли", "*.*")]
_AUDIO_TYPES = [("Аудіо", "*.mp3 *.wav *.m4a *.aac *.flac *.ogg"), ("Усі файли", "*.*")]
_IMAGE_TYPES = [("Зображення", "*.png *.webp *.jpg *.jpeg *.bmp"), ("Усі файли", "*.*")]
_TXT_TYPES = [("Текстові файли", "*.txt"), ("Усі файли", "*.*")]


def browse_pv_out(app) -> None:
    d = filedialog.askdirectory(title="Оберіть папку для збереження прев'ю")
    if d:
        app.pv_out_var.set(d)


def browse_form_list(form: MontageForm) -> None:
    if form.is_manual:
        f = filedialog.asksaveasfilename(
            title="Оберіть або задайте файл таймкодів",
            defaultextension=".txt",
            initialfile=Path(form.list_var.get() or DEFAULT_MANUAL_LIST).name,
            filetypes=_TXT_TYPES,
            confirmoverwrite=False,
        )
    else:
        f = filedialog.askopenfilename(title="Оберіть файл зі списком кліпів", filetypes=_TXT_TYPES)
    if f:
        form.list_var.set(f)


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
