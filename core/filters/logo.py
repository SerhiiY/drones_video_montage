"""Об'єднання блюру та накладання одного або кількох логотипів поверх фінального 1920x1080 кадру."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from core.config import (
    DEFAULT_BLUR_PRESET,
    DEFAULT_BLUR_STRENGTH,
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    DEFAULT_LOGO_X,
    DEFAULT_LOGO_Y,
    FINAL_H,
    FINAL_W,
)
from core.filters.blur import (
    _drawtext_suffix,
    base_video_filter,
    build_blur_filter_complex,
)


@dataclass(frozen=True)
class LogoOverlay:
    """Параметри одного логотипу для накладання на відео."""

    file: Path
    x: float = DEFAULT_LOGO_X
    y: float = DEFAULT_LOGO_Y
    scale: float = DEFAULT_LOGO_SCALE
    opacity: float = DEFAULT_LOGO_OPACITY


def normalize_logos(
    logos: Sequence[LogoOverlay] | None = None,
    logo_file: Path | None = None,
    logo_x: float = DEFAULT_LOGO_X,
    logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE,
    logo_opacity: float = DEFAULT_LOGO_OPACITY,
) -> list[LogoOverlay]:
    """Повертає нормалізований список логотипів (підтримує новий список і старі одиночні аргументи)."""
    if logos is not None:
        return list(logos)
    if logo_file is not None:
        return [
            LogoOverlay(
                file=logo_file,
                x=logo_x,
                y=logo_y,
                scale=logo_scale,
                opacity=logo_opacity,
            )
        ]
    return []


def build_clip_filter_complex(
    blur_preset: str = DEFAULT_BLUR_PRESET,
    blur_strength: int = DEFAULT_BLUR_STRENGTH,
    has_logo: bool = False,
    logo_x: float = DEFAULT_LOGO_X,
    logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE,
    logo_opacity: float = DEFAULT_LOGO_OPACITY,
    logos: Sequence[LogoOverlay] | None = None,
    label: str | None = None,
) -> str | None:
    """
    Об'єднує фільтри блюру та логотипів в один FFmpeg filter_complex.
    Логотипи накладаються ПІСЛЯ блюру та pad у порядку списку, тому завжди чіткі.
    Вхідні потоки логотипів у FFmpeg мають відповідати індексам [1:v], [2:v], ...
    """
    if logos is not None:
        logo_specs = [
            (item.x, item.y, item.scale, item.opacity) for item in logos
        ]
    elif has_logo:
        logo_specs = [(logo_x, logo_y, logo_scale, logo_opacity)]
    else:
        logo_specs = []

    if not logo_specs:
        return build_blur_filter_complex(
            blur_preset=blur_preset,
            blur_strength=blur_strength,
            label=label,
            output_pad="[vout]",
        )

    blur_fc = build_blur_filter_complex(
        blur_preset=blur_preset,
        blur_strength=blur_strength,
        label=None,
        output_pad="[vpre]",
    )
    parts: list[str] = [
        blur_fc if blur_fc is not None else f"[0:v]{base_video_filter()}[vpre]"
    ]

    prev_pad = "[vpre]"
    total = len(logo_specs)
    for idx, (raw_x, raw_y, raw_scale, raw_opacity) in enumerate(logo_specs, start=1):
        scale_pct = max(2.0, min(60.0, float(raw_scale)))
        opacity = max(0.05, min(1.0, float(raw_opacity)))
        logo_w = max(16, int(round(FINAL_W * (scale_pct / 100.0))) & ~1)
        lx = max(0, min(FINAL_W - 16, int(round(float(raw_x) * FINAL_W))))
        ly = max(0, min(FINAL_H - 16, int(round(float(raw_y) * FINAL_H))))

        is_last = idx == total
        logo_pad = f"[logo{idx}]"
        out_pad = "[vout]" if is_last else f"[vlogo{idx}]"
        label_suffix = _drawtext_suffix(label) if is_last else ""

        parts.append(
            f"[{idx}:v]scale={logo_w}:-1:flags=lanczos,format=rgba,"
            f"colorchannelmixer=aa={opacity:.3f}{logo_pad}"
        )
        parts.append(
            f"{prev_pad}{logo_pad}overlay="
            f"x=min(W-w\\,max(0\\,{lx})):"
            f"y=min(H-h\\,max(0\\,{ly})):"
            f"eof_action=repeat{label_suffix}{out_pad}"
        )
        prev_pad = out_pad

    return ";".join(parts)
