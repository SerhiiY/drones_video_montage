"""Оркестрація повної збірки монтажу (кліпи → музика → інтро/аутро → фінал)."""

import shutil
import threading
from collections.abc import Callable, Sequence
from pathlib import Path

from core.config import (
    DEFAULT_BLUR_PRESET, DEFAULT_BLUR_STRENGTH, DEFAULT_CLIP_DUR,
    DEFAULT_LOGO_OPACITY, DEFAULT_LOGO_SCALE, DEFAULT_LOGO_X, DEFAULT_LOGO_Y,
    DEFAULT_MUSIC_VOLUME, DEFAULT_TRIM_END, TEMP_DIR,
)
from core.ffmpeg_utils import get_duration
from core.filters import LogoOverlay
from core.montage.audio import attach_music_to_clips, concat_segments
from core.montage.clip_stage import encode_all_clips
from core.montage.encoders import encode_bumper_with_audio
from core.timecodes import fit_entries_to_budget, parse_selected_list


def run_montage_job(
    raw_dir: str | Path | Sequence[Path | str],
    selected_list: Path,
    final_output: Path,
    default_clip_dur: float = DEFAULT_CLIP_DUR,
    target_total_dur: float | None = None,
    trim_end: float = DEFAULT_TRIM_END,
    debug_labels: bool = False,
    blur_preset: str = DEFAULT_BLUR_PRESET,
    blur_strength: int = DEFAULT_BLUR_STRENGTH,
    logos: Sequence[LogoOverlay] | None = None,
    logo_file: Path | None = None,
    logo_x: float = DEFAULT_LOGO_X, logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE, logo_opacity: float = DEFAULT_LOGO_OPACITY,
    intro_file: Path | None = None, intro_start: float = 0.0, intro_dur: float = 5.0,
    outro_file: Path | None = None, outro_start: float = 0.0, outro_dur: float = 5.0,
    music_file: Path | None = None, music_start: float = 0.0, music_volume: float = DEFAULT_MUSIC_VOLUME,
    log: Callable[[str], None] = print,
    progress_cb: Callable[[int, int, str], None] | None = None,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Основна логіка збірки монтажу."""
    raw_entries = parse_selected_list(selected_list, log=log)
    if not raw_entries:
        raise ValueError(f"Файл '{selected_list}' порожній або не містить коректних рядків.")
    entries = [(f, p, d if d is not None else default_clip_dur) for f, p, d in raw_entries]

    max_clips_dur: float | None = None
    if target_total_dur is not None and target_total_dur > 0:
        bumpers = (intro_dur if intro_file else 0.0) + (outro_dur if outro_file else 0.0)
        max_clips_dur = target_total_dur - bumpers
        if max_clips_dur <= 0:
            raise ValueError(f"Бажана довжина ({target_total_dur:.1f} с) <= суми інтро та аутро ({bumpers:.1f} с).")
        log(f"Ліміт загальної довжини: {target_total_dur:.1f} с (бюджет кліпів ≤ {max_clips_dur:.1f} с)")

    if not final_output.suffix:
        final_output = final_output.with_suffix(".mp4")
    final_output.parent.mkdir(parents=True, exist_ok=True)
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR)
    TEMP_DIR.mkdir()

    est_clips, _ = fit_entries_to_budget(raw_entries, default_clip_dur, max_clips_dur)
    total = max(1, len(est_clips)) + 2 + int(intro_file is not None) + int(outro_file is not None)

    def _step(done: int, msg: str) -> None:
        if progress_cb:
            progress_cb(min(done, total), total, msg)

    try:
        clip_segments, done = encode_all_clips(
            entries=entries, raw_dir=raw_dir, trim_end=trim_end, debug_labels=debug_labels,
            blur_preset=blur_preset, blur_strength=blur_strength,
            logos=logos, logo_file=logo_file, logo_x=logo_x, logo_y=logo_y,
            logo_scale=logo_scale, logo_opacity=logo_opacity,
            max_clips_dur=max_clips_dur, log=log, on_step=_step, cancel_event=cancel_event,
        )
        if not clip_segments:
            raise RuntimeError("Не вдалося додати жодного кліпу (перевірте файли або бажану довжину відео).")

        clips_silent = TEMP_DIR / "clips_silent.mp4"
        concat_segments(clip_segments, TEMP_DIR / "clips_list.txt", clips_silent, cancel_event=cancel_event)

        log("\n--- Етап 2: звук на блок кліпів ---")
        _step(done, "Накладання аудіодоріжки...")
        clips_with_music = TEMP_DIR / "02_clips_with_music.mp4"
        attach_music_to_clips(
            clips_silent, clips_with_music, music_file, music_start, music_volume,
            log=log, cancel_event=cancel_event,
        )
        done += 1

        log("\n--- Етап 3: заставки та фінальна склейка ---")
        final_parts: list[Path] = []
        if intro_file is not None:
            log(f"  Обробка інтро зі звуком ({intro_dur} с)...")
            _step(done, "Кодування інтро...")
            intro_seg = TEMP_DIR / "01_intro.mp4"
            encode_bumper_with_audio(intro_file, intro_seg, intro_start, intro_dur, cancel_event)
            final_parts.append(intro_seg)
            done += 1

        final_parts.append(clips_with_music)

        if outro_file is not None:
            log(f"  Обробка аутро зі звуком ({outro_dur} с)...")
            _step(done, "Кодування аутро...")
            outro_seg = TEMP_DIR / "03_outro.mp4"
            encode_bumper_with_audio(outro_file, outro_seg, outro_start, outro_dur, cancel_event)
            final_parts.append(outro_seg)
            done += 1

        _step(done, "Фінальна склейка...")
        concat_segments(final_parts, TEMP_DIR / "final_list.txt", final_output, faststart=True, cancel_event=cancel_event)
        total_dur = get_duration(final_output)
        log(f"\nГотово! Фінальне відео: {final_output} (довжина {total_dur:.1f} с)")
        _step(total, f"Готово: {final_output.name} ({total_dur:.1f} с)")
        return final_output
    finally:
        if TEMP_DIR.exists():
            shutil.rmtree(TEMP_DIR)
