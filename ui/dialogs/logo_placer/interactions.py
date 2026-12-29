"""Обробка мишки: перетягування, зміна розміру за кут та масштабування колесом."""

import tkinter as tk
from collections.abc import Callable

from ui.dialogs.logo_placer.canvas_view import CANVAS_W, LogoCanvasView


def bind_canvas_interactions(
    view: LogoCanvasView,
    scale_var: tk.DoubleVar,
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
        hx2, hy2 = view.x + view.w + 4, view.y + view.h + 4
        return (hx2 - 16 <= px <= hx2) and (hy2 - 16 <= py <= hy2)

    def _on_logo(px: float, py: float) -> bool:
        return (view.x <= px <= view.x + view.w) and (view.y <= py <= view.y + view.h)

    def _mouse_down(event: tk.Event) -> None:
        if _on_handle(event.x, event.y):
            drag["mode"] = "resize"
            drag["start_x"] = event.x
            drag["start_scale"] = scale_var.get()
        elif _on_logo(event.x, event.y):
            drag["mode"] = "move"
            drag["dx"] = event.x - view.x
            drag["dy"] = event.y - view.y
        else:
            view.x = event.x - view.w / 2
            view.y = event.y - view.h / 2
            on_move()
            drag["mode"] = "move"
            drag["dx"] = event.x - view.x
            drag["dy"] = event.y - view.y

    def _mouse_drag(event: tk.Event) -> None:
        if drag["mode"] == "move":
            view.x = event.x - drag["dx"]
            view.y = event.y - drag["dy"]
            on_move()
        elif drag["mode"] == "resize":
            dx = event.x - drag["start_x"]
            new_scale = drag["start_scale"] + (dx / CANVAS_W) * 100.0
            scale_var.set(round(max(3.0, min(50.0, new_scale)), 1))
            on_scale()

    def _mouse_up(_event: tk.Event) -> None:
        drag["mode"] = None

    def _mouse_move(event: tk.Event) -> None:
        if _on_handle(event.x, event.y):
            view.canvas.config(cursor="size_nw_se")
        elif _on_logo(event.x, event.y):
            view.canvas.config(cursor="fleur")
        else:
            view.canvas.config(cursor="arrow")

    def _mouse_wheel(event: tk.Event) -> None:
        step = 1.0 if event.delta > 0 else -1.0
        scale_var.set(round(max(3.0, min(50.0, scale_var.get() + step)), 1))
        on_scale()

    c = view.canvas
    c.bind("<ButtonPress-1>", _mouse_down)
    c.bind("<B1-Motion>", _mouse_drag)
    c.bind("<ButtonRelease-1>", _mouse_up)
    c.bind("<Motion>", _mouse_move)
    c.bind("<MouseWheel>", _mouse_wheel)
