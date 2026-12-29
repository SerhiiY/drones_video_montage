"""Головна функція відкриття діалогового вікна розміщення логотипу."""

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from core.config import FINAL_H, FINAL_W
from ui.dialogs.logo_placer.controls import build_logo_controls
from ui.dialogs.logo_placer.interactions import bind_canvas_interactions
from ui.models import MontageForm

_IMG_TYPES = [("Зображення", "*.png *.webp *.jpg *.jpeg *.bmp"), ("Усі файли", "*.*")]


def open_logo_placer(
    root: tk.Tk,
    form: MontageForm,
    find_clip_fn: Callable[[MontageForm], Path | None],
    on_applied: Callable[[MontageForm], None],
) -> None:
    try:
        from ui.dialogs.logo_placer.canvas_view import CANVAS_H, CANVAS_W, LogoCanvasView
    except ImportError:
        messagebox.showerror(
            "Потрібна бібліотека Pillow",
            "Для інтерактивного вікна логотипу потрібен пакет Pillow (pip install pillow).",
        )
        return

    logo_raw = form.logo_file_var.get().strip()
    logo_path = Path(logo_raw) if logo_raw else None
    if logo_path is None or not logo_path.exists() or not logo_path.is_file():
        chosen = filedialog.askopenfilename(title="Оберіть файл логотипу", filetypes=_IMG_TYPES)
        if not chosen:
            return
        logo_path = Path(chosen)

    win = tk.Toplevel(root)
    win.title("Розміщення логотипу на відео (16:9)")
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)
    ttk.Label(
        frame,
        text="Перетягуйте логотип мишкою. Тягніть правий нижній кут рамки або крутіть колесо миші для розміру.",
        style="Hint.TLabel",
    ).pack(anchor=tk.W, pady=(0, 8))

    view = LogoCanvasView(frame, float(form.logo_x_var.get()), float(form.logo_y_var.get()))
    scale_var = tk.DoubleVar(value=max(3.0, min(50.0, float(form.logo_scale_var.get()))))
    opacity_var = tk.DoubleVar(value=max(10.0, min(100.0, float(form.logo_opacity_var.get()) * 100.0)))
    scale_lbl_var, opacity_lbl_var, coords_var, file_lbl_var = (
        tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
    )

    def _sync_labels() -> None:
        out_x, out_y = view.sync_geometry()
        out_w = max(16, int(round(FINAL_W * (scale_var.get() / 100.0))) & ~1)
        scale_lbl_var.set(f"{scale_var.get():.0f}% ({out_w} px)")
        opacity_lbl_var.set(f"{opacity_var.get():.0f}%")
        coords_var.set(f"Позиція у фіналі ({FINAL_W}×{FINAL_H}): X={out_x}, Y={out_y}")

    def _render(*_args: object) -> None:
        view.render_logo(scale_var.get(), opacity_var.get())
        _sync_labels()

    def _load_logo(path: Path) -> bool:
        try:
            view.load_logo(path)
            file_lbl_var.set(path.name)
            _render()
            return True
        except Exception as err:
            messagebox.showerror("Не вдалося відкрити логотип", f"{path}\n\n{err}", parent=win)
            return False

    def _change_file() -> None:
        chosen = filedialog.askopenfilename(parent=win, title="Оберіть файл логотипу", filetypes=_IMG_TYPES)
        if chosen:
            _load_logo(Path(chosen))

    def _apply() -> None:
        view.clamp_pos()
        if view.logo_path is not None:
            form.logo_file_var.set(str(view.logo_path))
        form.logo_x_var.set(round(view.x / CANVAS_W, 4))
        form.logo_y_var.set(round(view.y / CANVAS_H, 4))
        form.logo_scale_var.set(round(scale_var.get(), 2))
        form.logo_opacity_var.set(round(opacity_var.get() / 100.0, 3))
        form.use_logo.set(True)
        on_applied(form)
        win.destroy()

    bind_canvas_interactions(view, scale_var, on_move=_sync_labels, on_scale=_render)
    build_logo_controls(
        frame,
        scale_var=scale_var, opacity_var=opacity_var,
        scale_lbl_var=scale_lbl_var, opacity_lbl_var=opacity_lbl_var,
        coords_var=coords_var, file_lbl_var=file_lbl_var,
        on_render=_render,
        on_snap=lambda code: (view.snap(code), _sync_labels()),
        on_change_file=_change_file,
        on_reload_bg=lambda: view.load_bg_frame(find_clip_fn(form)),
        on_apply=_apply,
        on_cancel=win.destroy,
    )

    view.load_bg_frame(find_clip_fn(form))
    if not _load_logo(logo_path):
        win.destroy()
        return

    win.update_idletasks()
    px = root.winfo_rootx() + max(0, (root.winfo_width() - win.winfo_width()) // 2)
    py = root.winfo_rooty() + max(0, (root.winfo_height() - win.winfo_height()) // 2)
    win.geometry(f"+{px}+{py}")
