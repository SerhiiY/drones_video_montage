"""Збір і перевірка параметрів форми монтажу перед запуском run_montage_job."""

from pathlib import Path

from core.config import (
    DEFAULT_BLUR_STRENGTH,
    DEFAULT_MANUAL_LIST,
    DEFAULT_MUSIC_VOLUME,
    TIMECODES_DIR,
)
from core.filters import LogoOverlay
from core.paths import is_path_within
from core.timecode_generator import generate_timecodes_list
from ui.controllers.validators import parse_nonneg_float, validate_bumper, validate_raw_dirs
from ui.models import MontageForm, blur_preset_key, get_effective_logos


def extract_montage_params(app, form: MontageForm) -> dict:
    """Перевіряє всі поля форми монтажу і повертає kwargs для run_montage_job."""
    raw_dirs = validate_raw_dirs(form.raw_var.get(), "Папки з відео")

    list_raw = form.list_var.get().strip()
    if not list_raw and form.is_manual:
        TIMECODES_DIR.mkdir(parents=True, exist_ok=True)
        list_raw = str(TIMECODES_DIR / DEFAULT_MANUAL_LIST)
        form.list_var.set(list_raw)

    selected_list = Path(list_raw)
    if not selected_list.exists() or not selected_list.is_file():
        if form.is_manual:
            if not is_path_within(selected_list, TIMECODES_DIR):
                raise ValueError(
                    f"Файли таймкодів дозволено зберігати лише в папці:\n{TIMECODES_DIR}"
                )
            recursive = bool(form.recursive_var.get()) if form.recursive_var else False
            randomize = bool(form.randomize_var.get()) if form.randomize_var else False
            _, total = generate_timecodes_list(
                raw_dir=raw_dirs, output_list=selected_list,
                recursive=recursive, randomize=randomize, append_only_new=False,
            )
            app._append_log(f"[РУЧНИЙ] Автоматично створено файл таймкодів ({total} кліпів): {selected_list}")
            app._refresh_timecodes_list(form)
            app._refresh_form_stats(form)
        else:
            raise ValueError(f"Файл списку кліпів не знайдено:\n{selected_list}")

    blur_preset = blur_preset_key(form.blur_preset_var.get())
    blur_strength = DEFAULT_BLUR_STRENGTH
    if blur_preset != "none":
        blur_strength = int(parse_nonneg_float(form.blur_strength_var.get(), "Сила блюру", min_val=2.0))
        if blur_strength > 60:
            raise ValueError("Поле 'Сила блюру': значення має бути від 2 до 60.")

    intro_file, intro_start, intro_dur = validate_bumper(
        form.use_intro.get(), form.intro_file_var.get(), form.intro_start_var.get(), form.intro_dur_var.get(), "Інтро"
    )
    outro_file, outro_start, outro_dur = validate_bumper(
        form.use_outro.get(), form.outro_file_var.get(), form.outro_start_var.get(), form.outro_dur_var.get(), "Аутро"
    )

    target_total_dur: float | None = None
    target_raw = form.target_dur_var.get().strip()
    if target_raw:
        parsed_target = parse_nonneg_float(target_raw, "Бажана загальна довжина", min_val=0.0)
        if parsed_target > 0:
            bumpers = (intro_dur if intro_file else 0.0) + (outro_dur if outro_file else 0.0)
            if parsed_target <= bumpers:
                raise ValueError(
                    f"Бажана загальна довжина ({parsed_target:.1f} с) має бути "
                    f"більшою за суму інтро та аутро ({bumpers:.1f} с)."
                )
            target_total_dur = parsed_target

    music_file, music_start, music_volume = None, 0.0, DEFAULT_MUSIC_VOLUME
    if form.use_music.get():
        music_file = Path(form.music_file_var.get().strip())
        if not music_file.exists() or not music_file.is_file():
            raise ValueError(f"Файл музики не знайдено:\n{music_file}")
        music_start = parse_nonneg_float(form.music_start_var.get(), "Музика: старт", min_val=0.0)
        music_volume = parse_nonneg_float(form.music_vol_var.get(), "Музика: гучність", min_val=0.0)

    logo_overlays: list[LogoOverlay] = []
    if form.use_logo.get():
        effective_logos = get_effective_logos(form)
        if not effective_logos:
            raise ValueError("Увімкнено логотипи, але не обрано жодного файлу логотипу.")
        for idx, lg in enumerate(effective_logos, 1):
            logo_path = Path(lg.file)
            if not logo_path.exists() or not logo_path.is_file():
                raise ValueError(f"Файл логотипу #{idx} не знайдено:\n{lg.file}")
            logo_overlays.append(
                LogoOverlay(
                    file=logo_path,
                    x=max(0.0, min(1.0, float(lg.x))),
                    y=max(0.0, min(1.0, float(lg.y))),
                    scale=max(2.0, min(60.0, float(lg.scale))),
                    opacity=max(0.05, min(1.0, float(lg.opacity))),
                )
            )

    out_raw = form.output_var.get().strip()
    if not out_raw:
        raise ValueError("Вкажіть назву підсумкового відеофайлу.")

    return {
        "raw_dir": raw_dirs, "selected_list": selected_list, "final_output": Path(out_raw),
        "default_clip_dur": parse_nonneg_float(form.clip_dur_var.get(), "Довжина кліпу", min_val=0.1),
        "target_total_dur": target_total_dur,
        "trim_end": parse_nonneg_float(form.trim_end_var.get(), "Обрізка кінця", min_val=0.0),
        "debug_labels": form.debug_var.get(),
        "blur_preset": blur_preset, "blur_strength": blur_strength,
        "logos": logo_overlays,
        "intro_file": intro_file, "intro_start": intro_start, "intro_dur": intro_dur,
        "outro_file": outro_file, "outro_start": outro_start, "outro_dur": outro_dur,
        "music_file": music_file, "music_start": music_start, "music_volume": music_volume,
    }
