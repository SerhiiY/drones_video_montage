"""Об'єднання блюру та накладання логотипу поверх фінального 1920x1080 кадру."""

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


def build_clip_filter_complex(
    blur_preset: str = DEFAULT_BLUR_PRESET,
    blur_strength: int = DEFAULT_BLUR_STRENGTH,
    has_logo: bool = False,
    logo_x: float = DEFAULT_LOGO_X,
    logo_y: float = DEFAULT_LOGO_Y,
    logo_scale: float = DEFAULT_LOGO_SCALE,
    logo_opacity: float = DEFAULT_LOGO_OPACITY,
    label: str | None = None,
) -> str | None:
    """
    Об'єднує фільтри блюру та логотипу в один FFmpeg filter_complex.
    Логотип накладається ПІСЛЯ блюру та pad, тому завжди чіткий і на одному місці.
    """
    if not has_logo:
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
    base_part = blur_fc if blur_fc is not None else f"[0:v]{base_video_filter()}[vpre]"

    scale_pct = max(2.0, min(60.0, float(logo_scale)))
    opacity = max(0.05, min(1.0, float(logo_opacity)))
    logo_w = max(16, int(round(FINAL_W * (scale_pct / 100.0))) & ~1)
    lx = max(0, min(FINAL_W - 16, int(round(float(logo_x) * FINAL_W))))
    ly = max(0, min(FINAL_H - 16, int(round(float(logo_y) * FINAL_H))))

    logo_part = (
        f"[1:v]scale={logo_w}:-1:flags=lanczos,format=rgba,"
        f"colorchannelmixer=aa={opacity:.3f}[logo];"
        f"[vpre][logo]overlay="
        f"x=min(W-w\\,max(0\\,{lx})):"
        f"y=min(H-h\\,max(0\\,{ly})):"
        f"eof_action=repeat{_drawtext_suffix(label)}[vout]"
    )
    return f"{base_part};{logo_part}"
