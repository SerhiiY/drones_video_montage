"""Базовий фільтр нормалізації кадру та статичний блюр телеметрії / країв."""

import re
from pathlib import Path

from core.config import (
    BLUR_FILENAME_RULES,
    BLUR_PRESETS,
    DEFAULT_AUTO_BLUR_FALLBACK,
    DEFAULT_BLUR_PRESET,
    DEFAULT_BLUR_STRENGTH,
    DEFAULT_CENTER_WINDOW_PCT,
    FINAL_FPS,
    FINAL_H,
    FINAL_W,
)
from core.ffmpeg_text import escape_drawtext, find_font_filter


def resolve_blur_preset(blur_preset: str, filename: str | Path | None = None) -> str:
    """Повертає фактичний ключ пресету блюру; для 'auto' визначає його за назвою файлу."""
    preset_key = (blur_preset or "none").strip().lower()
    if preset_key != "auto":
        return preset_key if preset_key in BLUR_PRESETS else "none"
    if filename is not None:
        name = Path(filename).stem.lower()
        for pattern, target_key in BLUR_FILENAME_RULES:
            if re.search(pattern, name, flags=re.IGNORECASE):
                return target_key
    return DEFAULT_AUTO_BLUR_FALLBACK


def _rect_crop_overlay_expr(rx: float, ry: float, rw: float, rh: float) -> tuple[str, str, str, str, str, str]:
    cx = "0" if rx <= 0.0001 else f"trunc(iw*{rx:.4f}/2)*2"
    cy = "0" if ry <= 0.0001 else f"trunc(ih*{ry:.4f}/2)*2"
    cw = f"iw-({cx})" if rx + rw >= 0.999 else f"max(16\\,trunc(iw*{rw:.4f}/2)*2)"
    ch = f"ih-({cy})" if ry + rh >= 0.999 else f"max(16\\,trunc(ih*{rh:.4f}/2)*2)"
    ox = "0" if rx <= 0.0001 else f"trunc(W*{rx:.4f}/2)*2"
    oy = "0" if ry <= 0.0001 else f"trunc(H*{ry:.4f}/2)*2"
    return cx, cy, cw, ch, ox, oy


def _build_osd_terrain_filter(
    spec: dict,
    pre_blur: str,
    blur_expr: str,
    post_blur: str,
    output_pad: str,
) -> str:
    """Блюр усього кадру (OSD + місцевість), чіткі вікна keep_sharp та примусовий блюр force_blur поверх них."""
    keep_sharp: list[tuple[float, float, float, float]] = list(spec.get("keep_sharp", []))
    force_blur: list[tuple[float, float, float, float]] = list(spec.get("force_blur", []))

    if not keep_sharp:
        return f"[0:v]{pre_blur},{blur_expr}{post_blur}{output_pad}"

    parts = [
        f"[0:v]{pre_blur},split=2[bg_src][fg_src]",
        f"[bg_src]{blur_expr}[blurred_full]",
    ]

    if len(keep_sharp) == 1:
        s_pads = ["[fg_src]"]
    else:
        s_pads = [f"[s{i}]" for i in range(len(keep_sharp))]
        parts.append(f"[fg_src]split={len(keep_sharp)}" + "".join(s_pads))

    if not force_blur:
        b_base = "[blurred_full]"
        fb_pads: list[str] = []
    else:
        b_base = "[b0]"
        fb_pads = [f"[fb{i}]" for i in range(len(force_blur))]
        parts.append(f"[blurred_full]split={1 + len(force_blur)}{b_base}" + "".join(fb_pads))

    overlays: list[tuple[str, str, str]] = []
    for i, (rx, ry, rw, rh) in enumerate(keep_sharp):
        cx, cy, cw, ch, ox, oy = _rect_crop_overlay_expr(rx, ry, rw, rh)
        parts.append(f"{s_pads[i]}crop=w={cw}:h={ch}:x={cx}:y={cy}[sc{i}]")
        overlays.append((f"[sc{i}]", ox, oy))

    for i, (rx, ry, rw, rh) in enumerate(force_blur):
        cx, cy, cw, ch, ox, oy = _rect_crop_overlay_expr(rx, ry, rw, rh)
        parts.append(f"{fb_pads[i]}crop=w={cw}:h={ch}:x={cx}:y={cy}[fbc{i}]")
        overlays.append((f"[fbc{i}]", ox, oy))

    cur = b_base
    for idx, (pad, ox, oy) in enumerate(overlays):
        if idx == len(overlays) - 1:
            parts.append(f"{cur}{pad}overlay=x={ox}:y={oy}{post_blur}{output_pad}")
        else:
            nxt = f"[o{idx}]"
            parts.append(f"{cur}{pad}overlay=x={ox}:y={oy}{nxt}")
            cur = nxt

    return ";".join(parts)


def base_video_filter() -> str:
    return (
        f"fps={FINAL_FPS},"
        f"scale={FINAL_W}:{FINAL_H}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
        f"pad={FINAL_W}:{FINAL_H}:(ow-iw)/2:(oh-ih)/2:black,"
        f"setsar=1"
    )


def _safe_boxblur_filter(strength: int) -> str:
    """Формує boxblur із безпечним обмеженням радіуса для luma і chroma."""
    s = max(2, min(60, int(strength)))
    return (
        f"boxblur="
        f"lr=min({s}\\,max(1\\,trunc(min(w\\,h)/2)-1)):lp=2:"
        f"cr=min({s}\\,max(1\\,trunc(min(cw\\,ch)/2)-1)):cp=2"
    )


def _drawtext_suffix(label: str | None) -> str:
    if not label:
        return ""
    font_opt = find_font_filter()
    safe_label = escape_drawtext(label)
    return (
        f",drawtext={font_opt}text='{safe_label}':"
        f"x=12:y=12:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.65:boxborderw=6"
    )


def build_blur_filter_complex(
    blur_preset: str = DEFAULT_BLUR_PRESET,
    blur_strength: int = DEFAULT_BLUR_STRENGTH,
    center_window_pct: int = DEFAULT_CENTER_WINDOW_PCT,
    label: str | None = None,
    output_pad: str = "[vout]",
    filename: str | Path | None = None,
) -> str | None:
    """Будує FFmpeg filter_complex для блюру (після fps і scale, ДО pad)."""
    preset_key = resolve_blur_preset(blur_preset, filename=filename)
    if preset_key not in BLUR_PRESETS or preset_key == "none":
        return None

    _, spec = BLUR_PRESETS[preset_key]
    blur_expr = _safe_boxblur_filter(blur_strength)
    pre_blur = (
        f"fps={FINAL_FPS},"
        f"scale={FINAL_W}:{FINAL_H}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
        f"setsar=1,format=yuv420p"
    )
    post_blur = f",pad={FINAL_W}:{FINAL_H}:(ow-iw)/2:(oh-ih)/2:black{_drawtext_suffix(label)}"

    if isinstance(spec, dict) and spec.get("mode") == "osd_terrain":
        return _build_osd_terrain_filter(spec, pre_blur, blur_expr, post_blur, output_pad)

    if spec == "center_window":
        pct = max(20, min(85, int(center_window_pct))) / 100.0
        side = f"max(16\\,trunc(min(iw\\,ih)*{pct:.4f}/2)*2)"
        cy = "min(ih-oh\\,trunc((ih-oh)*0.62/2)*2)"
        oy = "min(H-h\\,trunc((H-h)*0.62/2)*2)"
        return (
            f"[0:v]{pre_blur},split=2[bg][fg];"
            f"[bg]{blur_expr}[blurred];"
            f"[fg]crop=w={side}:h={side}:x=trunc((iw-ow)/4)*2:y={cy}[sharp];"
            f"[blurred][sharp]overlay=x=trunc((W-w)/4)*2:y={oy}{post_blur}{output_pad}"
        )

    if not spec:
        return None

    n = len(spec)
    split_outs = "[b0]" + "".join(f"[z{i}]" for i in range(n))
    parts = [f"[0:v]{pre_blur},split={n + 1}{split_outs}"]
    overlay_coords: list[tuple[str, str]] = []

    for i, (rx, ry, rw, rh) in enumerate(spec):
        cx, cy, cw, ch, ox, oy = _rect_crop_overlay_expr(rx, ry, rw, rh)
        overlay_coords.append((ox, oy))
        parts.append(f"[z{i}]crop=w={cw}:h={ch}:x={cx}:y={cy},{blur_expr}[zb{i}]")

    cur = "[b0]"
    for i, (ox, oy) in enumerate(overlay_coords):
        if i == n - 1:
            parts.append(f"{cur}[zb{i}]overlay=x={ox}:y={oy}{post_blur}{output_pad}")
        else:
            nxt = f"[o{i}]"
            parts.append(f"{cur}[zb{i}]overlay=x={ox}:y={oy}{nxt}")
            cur = nxt
    return ";".join(parts)
