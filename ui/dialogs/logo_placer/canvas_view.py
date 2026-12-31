"""Полотно 16:9 для рендеру, масштабування та переміщення кількох логотипів."""

import tkinter as tk
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageTk

from core.config import FINAL_H, FINAL_W
from ui.dialogs.logo_placer.background import load_canvas_bg_photo

CANVAS_W, CANVAS_H = 800, 450


@dataclass
class CanvasLogoLayer:
    """Один логотип-шар на 16:9 полотні."""

    path: Path
    orig_img: Image.Image
    x: float
    y: float
    scale: float
    opacity_pct: float
    image_item: int
    w: int = 80
    h: int = 80
    photo: ImageTk.PhotoImage | None = None


class LogoCanvasView:
    """Керує рендером кількох логотипів, рамки виділення, ручки розміру та координат на 16:9 Canvas."""

    def __init__(self, parent) -> None:
        self.canvas = tk.Canvas(
            parent, width=CANVAS_W, height=CANVAS_H,
            bg="#1b1f26", highlightthickness=1,
            highlightbackground="#444c56", cursor="arrow",
        )
        self.canvas.pack()

        self.bg_photo = None
        self.layers: list[CanvasLogoLayer] = []
        self.selected_idx: int | None = None

        self.bg_item = self.canvas.create_image(0, 0, anchor=tk.NW, tags="bg")
        self.border_item = self.canvas.create_rectangle(
            0, 0, 10, 10, outline="#4fc3f7", dash=(4, 3), width=1,
            tags="logo_selection", state="hidden",
        )
        self.handle_item = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#4fc3f7", outline="#0b1929", width=1,
            tags="logo_selection", state="hidden",
        )

    @property
    def selected_layer(self) -> CanvasLogoLayer | None:
        if self.selected_idx is None or not (0 <= self.selected_idx < len(self.layers)):
            return None
        return self.layers[self.selected_idx]

    def _restack(self) -> None:
        for layer in self.layers:
            self.canvas.tag_raise(layer.image_item)
        self.canvas.tag_raise(self.border_item)
        self.canvas.tag_raise(self.handle_item)

    def load_bg_frame(self, clip: Path | None) -> None:
        self.bg_photo = load_canvas_bg_photo(self.canvas, self.bg_item, clip, CANVAS_W, CANVAS_H)
        self._restack()

    def add_layer(
        self,
        path: Path,
        x_norm: float,
        y_norm: float,
        scale: float,
        opacity_pct: float,
    ) -> int:
        with Image.open(path) as img:
            orig_img = img.convert("RGBA")

        item_id = self.canvas.create_image(0, 0, anchor=tk.NW, tags="logo_layer")
        layer = CanvasLogoLayer(
            path=path,
            orig_img=orig_img,
            x=max(0.0, min(1.0, float(x_norm))) * CANVAS_W,
            y=max(0.0, min(1.0, float(y_norm))) * CANVAS_H,
            scale=max(2.0, min(60.0, float(scale))),
            opacity_pct=max(5.0, min(100.0, float(opacity_pct))),
            image_item=item_id,
        )
        self.layers.append(layer)
        idx = len(self.layers) - 1
        self.selected_idx = idx
        self.render_layer(idx, layer.scale, layer.opacity_pct)
        self._restack()
        return idx

    def replace_layer_file(self, idx: int, path: Path) -> None:
        if not (0 <= idx < len(self.layers)):
            return
        with Image.open(path) as img:
            orig_img = img.convert("RGBA")
        layer = self.layers[idx]
        layer.path = path
        layer.orig_img = orig_img
        self.render_layer(idx, layer.scale, layer.opacity_pct)

    def remove_layer(self, idx: int) -> None:
        if not (0 <= idx < len(self.layers)):
            return
        layer = self.layers.pop(idx)
        self.canvas.delete(layer.image_item)
        if not self.layers:
            self.selected_idx = None
        elif self.selected_idx is not None:
            if self.selected_idx == idx:
                self.selected_idx = min(idx, len(self.layers) - 1)
            elif self.selected_idx > idx:
                self.selected_idx -= 1
        self.sync_selection_box()

    def move_layer_order(self, idx: int, delta: int) -> int | None:
        target = idx + delta
        if not (0 <= idx < len(self.layers)) or not (0 <= target < len(self.layers)):
            return None
        self.layers[idx], self.layers[target] = self.layers[target], self.layers[idx]
        if self.selected_idx == idx:
            self.selected_idx = target
        elif self.selected_idx == target:
            self.selected_idx = idx
        self._restack()
        self.sync_selection_box()
        return target

    def select_layer(self, idx: int | None) -> None:
        if idx is None or not (0 <= idx < len(self.layers)):
            self.selected_idx = None
        else:
            self.selected_idx = idx
        self.sync_selection_box()

    def hit_test_layer(self, px: float, py: float) -> int | None:
        for idx in range(len(self.layers) - 1, -1, -1):
            lg = self.layers[idx]
            if lg.x <= px <= lg.x + lg.w and lg.y <= py <= lg.y + lg.h:
                return idx
        return None

    def clamp_layer_pos(self, layer: CanvasLogoLayer) -> None:
        layer.x = max(0.0, min(float(CANVAS_W - layer.w), layer.x))
        layer.y = max(0.0, min(float(CANVAS_H - layer.h), layer.y))

    def render_layer(self, idx: int, scale_pct: float, opacity_pct: float) -> None:
        if not (0 <= idx < len(self.layers)):
            return
        layer = self.layers[idx]
        pct = max(2.0, min(60.0, float(scale_pct)))
        op_pct = max(5.0, min(100.0, float(opacity_pct)))
        layer.scale = pct
        layer.opacity_pct = op_pct

        disp_w = max(14, int(round(CANVAS_W * (pct / 100.0))))
        disp_h = max(14, int(round(disp_w * (layer.orig_img.height / layer.orig_img.width))))
        if disp_h > CANVAS_H - 4:
            disp_h = CANVAS_H - 4
            disp_w = max(14, int(round(disp_h * (layer.orig_img.width / layer.orig_img.height))))

        resized = layer.orig_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
        op = op_pct / 100.0
        if op < 0.999:
            r_ch, g_ch, b_ch, a_ch = resized.split()
            resized = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch.point(lambda v: int(v * op))))

        layer.w, layer.h = disp_w, disp_h
        layer.photo = ImageTk.PhotoImage(resized)
        self.canvas.itemconfig(layer.image_item, image=layer.photo)
        self.sync_layer_geometry(idx)

    def sync_layer_geometry(self, idx: int) -> tuple[int, int]:
        layer = self.layers[idx]
        self.clamp_layer_pos(layer)
        self.canvas.coords(layer.image_item, layer.x, layer.y)
        if idx == self.selected_idx:
            self.sync_selection_box()
        return self.layer_final_coords(layer)

    @staticmethod
    def layer_final_coords(layer: CanvasLogoLayer) -> tuple[int, int]:
        return (
            int(round((layer.x / CANVAS_W) * FINAL_W)),
            int(round((layer.y / CANVAS_H) * FINAL_H)),
        )

    def sync_selection_box(self) -> tuple[int, int] | None:
        layer = self.selected_layer
        if layer is None:
            self.canvas.itemconfig(self.border_item, state="hidden")
            self.canvas.itemconfig(self.handle_item, state="hidden")
            return None
        self.clamp_layer_pos(layer)
        x, y, w, h = layer.x, layer.y, layer.w, layer.h
        self.canvas.coords(layer.image_item, x, y)
        self.canvas.coords(self.border_item, x, y, x + w, y + h)
        self.canvas.coords(self.handle_item, x + w - 9, y + h - 9, x + w + 1, y + h + 1)
        self.canvas.itemconfig(self.border_item, state="normal")
        self.canvas.itemconfig(self.handle_item, state="normal")
        self.canvas.tag_raise(self.border_item)
        self.canvas.tag_raise(self.handle_item)
        return self.layer_final_coords(layer)

    def snap_selected(self, pos: str) -> None:
        layer = self.selected_layer
        if layer is None:
            return
        mx, my = CANVAS_W * 0.03, CANVAS_H * 0.03
        if pos == "tl":
            layer.x, layer.y = mx, my
        elif pos == "tr":
            layer.x, layer.y = CANVAS_W - layer.w - mx, my
        elif pos == "ml":
            layer.x, layer.y = mx, (CANVAS_H - layer.h) / 2
        elif pos == "mr":
            layer.x, layer.y = CANVAS_W - layer.w - mx, (CANVAS_H - layer.h) / 2
        elif pos == "bl":
            layer.x, layer.y = mx, CANVAS_H - layer.h - my
        elif pos == "br":
            layer.x, layer.y = CANVAS_W - layer.w - mx, CANVAS_H - layer.h - my
        elif pos == "center":
            layer.x, layer.y = (CANVAS_W - layer.w) / 2, (CANVAS_H - layer.h) / 2
        self.sync_selection_box()
