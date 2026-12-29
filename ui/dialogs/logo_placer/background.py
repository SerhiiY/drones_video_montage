"""Фон для 16:9 полотна логотипу: реальний кадр відео або сітка."""

import tempfile
from pathlib import Path

from PIL import Image, ImageTk

from core.ffmpeg_text import extract_preview_frame


def draw_safe_grid(canvas, width: int, height: int) -> None:
    canvas.delete("grid")
    for frac in (1 / 3, 2 / 3):
        gx, gy = int(width * frac), int(height * frac)
        canvas.create_line(gx, 0, gx, height, fill="#2e3540", dash=(3, 4), tags="grid")
        canvas.create_line(0, gy, width, gy, fill="#2e3540", dash=(3, 4), tags="grid")
    mx, my = int(width * 0.05), int(height * 0.05)
    canvas.create_rectangle(mx, my, width - mx, height - my, outline="#3c4654", dash=(4, 4), tags="grid")
    cx, cy = width // 2, height // 2
    canvas.create_line(cx - 12, cy, cx + 12, cy, fill="#4d596b", tags="grid")
    canvas.create_line(cx, cy - 12, cx, cy + 12, fill="#4d596b", tags="grid")
    canvas.tag_raise("logo_layer")


def load_canvas_bg_photo(
    canvas, bg_item: int, clip: Path | None, width: int, height: int
):
    """Завантажує кадр із відео як фон Canvas або малює сітку. Повертає PhotoImage | None."""
    if clip is not None:
        tmp_jpg = Path(tempfile.gettempdir()) / "_montage_logo_bg.jpg"
        if extract_preview_frame(clip, tmp_jpg, width=width, height=height) and tmp_jpg.exists():
            try:
                with Image.open(tmp_jpg) as bg_img:
                    photo = ImageTk.PhotoImage(bg_img.convert("RGB"))
                canvas.itemconfig(bg_item, image=photo)
                canvas.delete("grid")
                mx, my = int(width * 0.03), int(height * 0.03)
                canvas.create_rectangle(
                    mx, my, width - mx, height - my,
                    outline="#ffffff", dash=(3, 6), stipple="gray25", tags="grid",
                )
                canvas.tag_raise("logo_layer")
                return photo
            except Exception:
                pass
    canvas.itemconfig(bg_item, image="")
    draw_safe_grid(canvas, width, height)
    return None
