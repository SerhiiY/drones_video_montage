"""Обробка мишки: вибір, перетягування, зміна розміру за кут та масштабування колесом."""

import tkinter as tk
from collections.abc import Callable

from ui.dialogs.logo_placer.canvas_view import CANVAS_W, LogoCanvasView


def bind_canvas_interactions(
    view: LogoCanvasView,
    scale_var: tk.DoubleVar,
    on_select: Callable[[int], None],
    on_move: Callable[[], None],
    on_scale: Callable[[], None],
) -> None:
    drag: dict = {
        "mode": None,
        "dx": 0.0,
        "dy": 0.0,
        "start_x": 0.0,
        "start_scale": 12.0,
    }

    def _on_handle(px: float, py: float) -> bool:
        layer = view.selected_layer
        if layer is None:
            return False
        hx2, hy2 = layer.x + layer.w + 4, layer.y + layer.h + 4
        return (hx2 - 16 <= px <= hx2) and (hy2 - 16 <= py <= hy2)

    def _mouse_down(event: tk.Event) -> None:
        if _on_handle(event.x, event.y):
            drag["mode"] = "resize"
            drag["start_x"] = event.x
            drag["start_scale"] = scale_var.get()
            return

        hit = view.hit_test_layer(event.x, event.y)
        if hit is not None:
            if hit != view.selected_idx:
                on_select(hit)
            layer = view.selected_layer
            if layer is not None:
                drag["mode"] = "move"
                drag["dx"] = event.x - layer.x
                drag["dy"] = event.y - layer.y
            return

        layer = view.selected_layer
        if layer is not None:
            layer.x = event.x - layer.w / 2
            layer.y = event.y - layer.h / 2
            on_move()
            drag["mode"] = "move"
            drag["dx"] = event.x - layer.x
            drag["dy"] = event.y - layer.y

    def _mouse_drag(event: tk.Event) -> None:
        layer = view.selected_layer
        if layer is None:
            return
        if drag["mode"] == "move":
            layer.x = event.x - drag["dx"]
            layer.y = event.y - drag["dy"]
            on_move()
        elif drag["mode"] == "resize":
            dx = event.x - drag["start_x"]
            new_scale = drag["start_scale"] + (dx / CANVAS_W) * 100.0
            scale_var.set(round(max(2.0, min(60.0, new_scale)), 1))
            on_scale()

    def _mouse_up(_event: tk.Event) -> None:
        drag["mode"] = None

    def _mouse_move(event: tk.Event) -> None:
        if _on_handle(event.x, event.y):
            view.canvas.config(cursor="size_nw_se")
        elif view.hit_test_layer(event.x, event.y) is not None:
            view.canvas.config(cursor="fleur")
        else:
            view.canvas.config(cursor="arrow")

    def _mouse_wheel(event: tk.Event) -> None:
        if view.selected_layer is None:
            return
        step = 1.0 if event.delta > 0 else -1.0
        scale_var.set(round(max(2.0, min(60.0, scale_var.get() + step)), 1))
        on_scale()

    c = view.canvas
    c.bind("<ButtonPress-1>", _mouse_down)
    c.bind("<B1-Motion>", _mouse_drag)
    c.bind("<ButtonRelease-1>", _mouse_up)
    c.bind("<Motion>", _mouse_move)
    c.bind("<MouseWheel>", _mouse_wheel)
