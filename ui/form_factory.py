"""Фабрика створення ініціалізованої форми MontageForm."""

import tkinter as tk

from core.config import (
    BLUR_PRESETS,
    DATA_DIR,
    DEFAULT_BLUR_PRESET,
    DEFAULT_BLUR_STRENGTH,
    DEFAULT_CLIP_DUR,
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    DEFAULT_LOGO_X,
    DEFAULT_LOGO_Y,
    DEFAULT_MANUAL_LIST,
    DEFAULT_MANUAL_OUTPUT,
    DEFAULT_MUSIC_VOLUME,
    DEFAULT_OUTPUT_NAME,
    DEFAULT_RAW_DIR,
    DEFAULT_SELECTED_LIST,
    DEFAULT_TRIM_END,
)
from ui.models import MontageForm


def create_montage_form(name: str, is_manual: bool) -> MontageForm:
    """Створює ініціалізовану форму зі значеннями за замовчуванням."""
    if is_manual:
        default_list = str(DATA_DIR / DEFAULT_MANUAL_LIST) if DATA_DIR.is_dir() else DEFAULT_MANUAL_LIST
        default_out = str(DATA_DIR / DEFAULT_MANUAL_OUTPUT) if DATA_DIR.is_dir() else DEFAULT_MANUAL_OUTPUT
    else:
        default_list = DEFAULT_SELECTED_LIST
        default_out = DEFAULT_OUTPUT_NAME

    return MontageForm(
        name=name,
        is_manual=is_manual,
        raw_var=tk.StringVar(value=DEFAULT_RAW_DIR),
        list_var=tk.StringVar(value=default_list),
        clip_dur_var=tk.StringVar(value=str(DEFAULT_CLIP_DUR)),
        target_dur_var=tk.StringVar(value=""),
        trim_end_var=tk.StringVar(value=str(DEFAULT_TRIM_END)),
        debug_var=tk.BooleanVar(value=False),
        blur_preset_var=tk.StringVar(value=BLUR_PRESETS[DEFAULT_BLUR_PRESET][0]),
        blur_strength_var=tk.StringVar(value=str(DEFAULT_BLUR_STRENGTH)),
        use_intro=tk.BooleanVar(value=False),
        intro_file_var=tk.StringVar(),
        intro_start_var=tk.StringVar(value="0.0"),
        intro_dur_var=tk.StringVar(value="5.0"),
        use_outro=tk.BooleanVar(value=False),
        outro_file_var=tk.StringVar(),
        outro_start_var=tk.StringVar(value="0.0"),
        outro_dur_var=tk.StringVar(value="5.0"),
        use_music=tk.BooleanVar(value=False),
        music_file_var=tk.StringVar(),
        music_start_var=tk.StringVar(value="0.0"),
        music_vol_var=tk.StringVar(value=str(DEFAULT_MUSIC_VOLUME)),
        use_logo=tk.BooleanVar(value=False),
        logo_file_var=tk.StringVar(),
        logo_x_var=tk.DoubleVar(value=DEFAULT_LOGO_X),
        logo_y_var=tk.DoubleVar(value=DEFAULT_LOGO_Y),
        logo_scale_var=tk.DoubleVar(value=DEFAULT_LOGO_SCALE),
        logo_opacity_var=tk.DoubleVar(value=DEFAULT_LOGO_OPACITY),
        output_var=tk.StringVar(value=default_out),
        recursive_var=tk.BooleanVar(value=False) if is_manual else None,
        randomize_var=tk.BooleanVar(value=False) if is_manual else None,
    )
