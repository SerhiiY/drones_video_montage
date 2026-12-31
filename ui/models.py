"""Модель форми MontageForm, конфіг логотипів та прапорці прихованих полів UI."""

import tkinter as tk
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

from core.config import (
    BLUR_PRESETS,
    DEFAULT_BLUR_PRESET,
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    DEFAULT_LOGO_X,
    DEFAULT_LOGO_Y,
)

# Приховані за замовчуванням елементи інтерфейсу (логіка в коді збережена)
SHOW_TRIM_END_FIELD = False
SHOW_DEBUG_LABELS_OPTION = False

_DEFAULT_LOGO_SLOTS: tuple[tuple[float, float], ...] = (
    (DEFAULT_LOGO_X, DEFAULT_LOGO_Y),  # верх-право
    (0.03, 0.04),                      # верх-ліво
    (0.84, 0.80),                      # низ-право
    (0.03, 0.80),                      # низ-ліво
)


def default_logo_position(index: int) -> tuple[float, float]:
    """Повертає стартову позицію (x, y) для i-го логотипу, щоб вони не накладалися."""
    if 0 <= index < len(_DEFAULT_LOGO_SLOTS):
        return _DEFAULT_LOGO_SLOTS[index]
    offset = ((index - len(_DEFAULT_LOGO_SLOTS)) % 5) * 0.04
    return (min(0.80, 0.42 + offset), min(0.80, 0.06 + offset))


def plural_logos(n: int) -> str:
    """Відмінювання слова 'логотип' українською."""
    r100, r10 = n % 100, n % 10
    if 11 <= r100 <= 14:
        return f"{n} логотипів"
    if r10 == 1:
        return f"{n} логотип"
    if 2 <= r10 <= 4:
        return f"{n} логотипи"
    return f"{n} логотипів"


@dataclass
class LogoConfig:
    """Налаштування одного логотипу в GUI-формі та файлі конфігурації."""

    file: str
    x: float = DEFAULT_LOGO_X
    y: float = DEFAULT_LOGO_Y
    scale: float = DEFAULT_LOGO_SCALE
    opacity: float = DEFAULT_LOGO_OPACITY

    def to_dict(self) -> dict:
        return {
            "file": self.file,
            "x": round(max(0.0, min(1.0, float(self.x))), 4),
            "y": round(max(0.0, min(1.0, float(self.y))), 4),
            "scale": round(max(2.0, min(60.0, float(self.scale))), 2),
            "opacity": round(max(0.05, min(1.0, float(self.opacity))), 3),
        }

    @classmethod
    def from_dict(cls, data: object) -> "LogoConfig | None":
        if not isinstance(data, dict):
            return None
        file_str = str(data.get("file", "")).strip()
        if not file_str:
            return None

        def _clamp(key: str, default: float, lo: float, hi: float) -> float:
            try:
                return max(lo, min(hi, float(data.get(key, default))))
            except (TypeError, ValueError):
                return default

        return cls(
            file=file_str,
            x=_clamp("x", DEFAULT_LOGO_X, 0.0, 1.0),
            y=_clamp("y", DEFAULT_LOGO_Y, 0.0, 1.0),
            scale=_clamp("scale", DEFAULT_LOGO_SCALE, 2.0, 60.0),
            opacity=_clamp("opacity", DEFAULT_LOGO_OPACITY, 0.05, 1.0),
        )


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
    logos: list[LogoConfig] = field(default_factory=list)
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
    timecodes_combo: ttk.Combobox | None = None
    blur_strength_entry: ttk.Entry | None = None
    logo_entry: ttk.Entry | None = None
    intro_widgets: list[ttk.Widget] = field(default_factory=list)
    outro_widgets: list[ttk.Widget] = field(default_factory=list)
    music_widgets: list[ttk.Widget] = field(default_factory=list)
    logo_widgets: list[ttk.Widget] = field(default_factory=list)
    last_clip_count: int = 0
    last_folder_count: int = 0


def sync_form_logo_display(form: MontageForm) -> None:
    """Оновлює текстове поле logo_file_var та стан редагування зі списку form.logos."""
    if not form.logos:
        form.logo_file_var.set("")
        form.logo_x_var.set(DEFAULT_LOGO_X)
        form.logo_y_var.set(DEFAULT_LOGO_Y)
        form.logo_scale_var.set(DEFAULT_LOGO_SCALE)
        form.logo_opacity_var.set(DEFAULT_LOGO_OPACITY)
    elif len(form.logos) == 1:
        lg = form.logos[0]
        form.logo_file_var.set(lg.file)
        form.logo_x_var.set(lg.x)
        form.logo_y_var.set(lg.y)
        form.logo_scale_var.set(lg.scale)
        form.logo_opacity_var.set(lg.opacity)
    else:
        names = ", ".join(Path(lg.file).name for lg in form.logos)
        form.logo_file_var.set(f"{plural_logos(len(form.logos))}: {names}")
        lg = form.logos[0]
        form.logo_x_var.set(lg.x)
        form.logo_y_var.set(lg.y)
        form.logo_scale_var.set(lg.scale)
        form.logo_opacity_var.set(lg.opacity)


def get_effective_logos(form: MontageForm) -> list[LogoConfig]:
    """Повертає актуальний список логотипів з урахуванням ручного введення у поле logo_file_var."""
    if len(form.logos) > 1:
        return list(form.logos)

    raw = form.logo_file_var.get().strip()
    if len(form.logos) == 1:
        if not raw:
            return []
        if raw != form.logos[0].file:
            form.logos[0].file = raw
        return list(form.logos)

    if raw:
        return [
            LogoConfig(
                file=raw,
                x=float(form.logo_x_var.get()),
                y=float(form.logo_y_var.get()),
                scale=float(form.logo_scale_var.get()),
                opacity=float(form.logo_opacity_var.get()),
            )
        ]
    return []
