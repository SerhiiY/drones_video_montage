"""Полотно 16:9 для рендеру, масштабування та переміщення логотипу."""

import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

from core.config import FINAL_H, FINAL_W
from ui.dialogs.logo_placer.background import load_canvas_bg_photo

CANVAS_W, CANVAS_H = 800, 450


class LogoCanvasView:
    """Керує рендером логотипу, рамки, кута-ручки та координат на 16:9 Canvas."""

    def __init__(self, parent, init_x: float, init_y: float) -> None:
        self.canvas = tk.Canvas(
            parent, width=CANVAS_W, height=CANVAS_H,
            bg="#1b1f26", highlightthickness=1,
            highlightbackground="#444c56", cursor="arrow",
        )
        self.canvas.pack()

        self.logo_path: Path | None = None
        self.orig_img: Image.Image | None = None
        self.bg_photo = None
        self.logo_photo = None
        self.x = max(0.0, min(1.0, init_x)) * CANVAS_W
        self.y = max(0.0, min(1.0, init_y)) * CANVAS_H
        self.w = 80
        self.h = 80

        self.bg_item = self.canvas.create_image(0, 0, anchor=tk.NW, tags="bg")
        self.logo_item = self.canvas.create_image(0, 0, anchor=tk.NW, tags="logo_layer")
        self.border_item = self.canvas.create_rectangle(
            0, 0, 10, 10, outline="#4fc3f7", dash=(4, 3), width=1, tags="logo_layer"
        )
        self.handle_item = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#4fc3f7", outline="#0b1929", width=1, tags="logo_layer"
        )

    def load_bg_frame(self, clip: Path | None) -> None:
        self.bg_photo = load_canvas_bg_photo(self.canvas, self.bg_item, clip, CANVAS_W, CANVAS_H)

    def load_logo(self, path: Path) -> None:
        with Image.open(path) as img:
            self.orig_img = img.convert("RGBA")
        self.logo_path = path

    def clamp_pos(self) -> None:
        self.x = max(0.0, min(float(CANVAS_W - self.w), self.x))
        self.y = max(0.0, min(float(CANVAS_H - self.h), self.y))

    def render_logo(self, scale_pct: float, opacity_pct: float) -> None:
        if self.orig_img is None:
            return
        pct = max(3.0, min(50.0, float(scale_pct)))
        disp_w = max(14, int(round(CANVAS_W * (pct / 100.0))))
        disp_h = max(14, int(round(disp_w * (self.orig_img.height / self.orig_img.width))))
        if disp_h > CANVAS_H - 4:
            disp_h = CANVAS_H - 4
            disp_w = max(14, int(round(disp_h * (self.orig_img.width / self.orig_img.height))))

        resized = self.orig_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
        op = max(0.05, min(1.0, float(opacity_pct) / 100.0))
        if op < 0.999:
            r_ch, g_ch, b_ch, a_ch = resized.split()
            resized = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch.point(lambda v: int(v * op))))

        self.w, self.h = disp_w, disp_h
        self.logo_photo = ImageTk.PhotoImage(resized)
        self.canvas.itemconfig(self.logo_item, image=self.logo_photo)

    def sync_geometry(self) -> tuple[int, int]:
        self.clamp_pos()
        x, y, w, h = self.x, self.y, self.w, self.h
        self.canvas.coords(self.logo_item, x, y)
        self.canvas.coords(self.border_item, x, y, x + w, y + h)
        self.canvas.coords(self.handle_item, x + w - 9, y + h - 9, x + w + 1, y + h + 1)
        return int(round((x / CANVAS_W) * FINAL_W)), int(round((y / CANVAS_H) * FINAL_H))

    def snap(self, pos: str) -> None:
        mx, my = CANVAS_W * 0.03, CANVAS_H * 0.03
        if pos == "tl":
            self.x, self.y = mx, my
        elif pos == "tr":
            self.x, self.y = CANVAS_W - self.w - mx, my
        elif pos == "bl":
            self.x, self.y = mx, CANVAS_H - self.h - my
        elif pos == "br":
            self.x, self.y = CANVAS_W - self.w - mx, CANVAS_H - self.h - my
        elif pos == "center":
            self.x, self.y = (CANVAS_W - self.w) / 2, (CANVAS_H - self.h) / 2
