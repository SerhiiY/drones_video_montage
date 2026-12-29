"""Модель форми MontageForm та прапорці відображення прихованих полів UI."""

import tkinter as tk
from dataclasses import dataclass, field
from tkinter import ttk

from core.config import BLUR_PRESETS, DEFAULT_BLUR_PRESET

# Приховані за замовчуванням елементи інтерфейсу (логіка в коді збережена)
SHOW_TRIM_END_FIELD = False
SHOW_DEBUG_LABELS_OPTION = False


def blur_preset_key(label: str) -> str:
    """Перетворює назву пресету блюру з випадаючого списку у внутрішній ключ."""
    for key, (lbl, _) in BLUR_PRESETS.items():
        if lbl == label or key == label:
            return key
    return DEFAULT_BLUR_PRESET


@dataclass
class MontageForm:
    """Зберігає змінні та віджети однієї форми збірки монтажу (ШІ або Ручний)."""

    name: str
    is_manual: bool
    raw_var: tk.StringVar
    list_var: tk.StringVar
    clip_dur_var: tk.StringVar
    target_dur_var: tk.StringVar
    trim_end_var: tk.StringVar
    debug_var: tk.BooleanVar
    blur_preset_var: tk.StringVar
    blur_strength_var: tk.StringVar
    use_intro: tk.BooleanVar
    intro_file_var: tk.StringVar
    intro_start_var: tk.StringVar
    intro_dur_var: tk.StringVar
    use_outro: tk.BooleanVar
    outro_file_var: tk.StringVar
    outro_start_var: tk.StringVar
    outro_dur_var: tk.StringVar
    use_music: tk.BooleanVar
    music_file_var: tk.StringVar
    music_start_var: tk.StringVar
    music_vol_var: tk.StringVar
    use_logo: tk.BooleanVar
    logo_file_var: tk.StringVar
    logo_x_var: tk.DoubleVar
    logo_y_var: tk.DoubleVar
    logo_scale_var: tk.DoubleVar
    logo_opacity_var: tk.DoubleVar
    output_var: tk.StringVar
    recursive_var: tk.BooleanVar | None = None
    randomize_var: tk.BooleanVar | None = None

    # Віджети, що заповнюються при побудові UI
    folder_hint: ttk.Label | None = None
    list_hint: ttk.Label | None = None
    bpm_hint: ttk.Label | None = None
    total_hint: ttk.Label | None = None
    total_details_hint: ttk.Label | None = None
    lbl_intro_info: ttk.Label | None = None
    lbl_outro_info: ttk.Label | None = None
    lbl_music_info: ttk.Label | None = None
    lbl_logo_info: ttk.Label | None = None
    btn_start: ttk.Button | None = None
    btn_gen_list: ttk.Button | None = None
    blur_strength_entry: ttk.Entry | None = None
    intro_widgets: list[ttk.Widget] = field(default_factory=list)
    outro_widgets: list[ttk.Widget] = field(default_factory=list)
    music_widgets: list[ttk.Widget] = field(default_factory=list)
    logo_widgets: list[ttk.Widget] = field(default_factory=list)
    last_clip_count: int = 0
    last_folder_count: int = 0
