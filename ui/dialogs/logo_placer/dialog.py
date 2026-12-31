"""Головна функція відкриття діалогового вікна розміщення кількох логотипів."""

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from core.config import (
    DEFAULT_LOGO_OPACITY,
    DEFAULT_LOGO_SCALE,
    FINAL_H,
    FINAL_W,
)
from ui.dialogs.logo_placer.controls import build_logo_controls
from ui.dialogs.logo_placer.interactions import bind_canvas_interactions
from ui.models import (
    LogoConfig,
    MontageForm,
    default_logo_position,
    get_effective_logos,
    sync_form_logo_display,
)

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
            "Для інтерактивного вікна логотипів потрібен пакет Pillow (pip install pillow).",
        )
        return

    initial_configs: list[LogoConfig] = []
    missing_files: list[str] = []
    for lg in get_effective_logos(form):
        p = Path(lg.file)
        if p.exists() and p.is_file():
            initial_configs.append(lg)
        else:
            missing_files.append(lg.file)

    if missing_files:
        messagebox.showwarning(
            "Файли логотипів не знайдено",
            "Не вдалося знайти:\n" + "\n".join(missing_files),
            parent=root,
        )

    if not initial_configs:
        chosen = filedialog.askopenfilenames(
            title="Оберіть один або кілька файлів логотипів",
            filetypes=_IMG_TYPES,
        )
        if not chosen:
            return
        for idx, file_str in enumerate(chosen):
            x, y = default_logo_position(idx)
            initial_configs.append(LogoConfig(file=file_str, x=x, y=y))

    win = tk.Toplevel(root)
    win.title("Розміщення логотипів на відео (16:9)")
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    frame = ttk.Frame(win, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)
    ttk.Label(
        frame,
        text="Клікніть по логотипу, щоб вибрати його, і перетягуйте мишкою. Кутик рамки або колесо миші — розмір.",
        style="Hint.TLabel",
    ).pack(anchor=tk.W, pady=(0, 8))

    view = LogoCanvasView(frame)
    scale_var = tk.DoubleVar(value=DEFAULT_LOGO_SCALE)
    opacity_var = tk.DoubleVar(value=DEFAULT_LOGO_OPACITY * 100.0)
    scale_lbl_var, opacity_lbl_var, coords_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    syncing_controls = False

    def _format_layer_row(idx: int) -> str:
        layer = view.layers[idx]
        out_x, out_y = view.layer_final_coords(layer)
        return (
            f"{idx + 1}. {layer.path.name}  —  "
            f"{layer.scale:.0f}%, прозорість {layer.opacity_pct:.0f}%, ({out_x}, {out_y})"
        )

    def _refresh_listbox() -> None:
        lb = controls.listbox
        lb.delete(0, tk.END)
        for i in range(len(view.layers)):
            lb.insert(tk.END, _format_layer_row(i))
        if view.selected_idx is not None and 0 <= view.selected_idx < len(view.layers):
            lb.selection_clear(0, tk.END)
            lb.selection_set(view.selected_idx)
            lb.see(view.selected_idx)

    def _refresh_controls_state() -> None:
        nonlocal syncing_controls
        layer = view.selected_layer
        has_sel = layer is not None
        sel_idx = view.selected_idx if view.selected_idx is not None else -1

        state = tk.NORMAL if has_sel else tk.DISABLED
        controls.scale_slider.config(state=state)
        controls.opacity_slider.config(state=state)
        controls.btn_replace.config(state=state)
        controls.btn_remove.config(state=state)
        controls.btn_up.config(state=tk.NORMAL if has_sel and sel_idx > 0 else tk.DISABLED)
        controls.btn_down.config(
            state=tk.NORMAL if has_sel and sel_idx < len(view.layers) - 1 else tk.DISABLED
        )
        for b in controls.snap_buttons:
            b.config(state=state)

        syncing_controls = True
        try:
            if layer is not None:
                scale_var.set(round(layer.scale, 1))
                opacity_var.set(round(layer.opacity_pct, 1))
                out_x, out_y = view.layer_final_coords(layer)
                out_w = max(16, int(round(FINAL_W * (layer.scale / 100.0))) & ~1)
                scale_lbl_var.set(f"{layer.scale:.0f}% ({out_w} px)")
                opacity_lbl_var.set(f"{layer.opacity_pct:.0f}%")
                coords_var.set(f"Позиція ({FINAL_W}×{FINAL_H}): X={out_x}, Y={out_y}")
            else:
                scale_lbl_var.set("—")
                opacity_lbl_var.set("—")
                coords_var.set("Немає логотипів")
        finally:
            syncing_controls = False

    def _sync_after_move() -> None:
        coords = view.sync_selection_box()
        if coords is not None and view.selected_idx is not None:
            out_x, out_y = coords
            coords_var.set(f"Позиція ({FINAL_W}×{FINAL_H}): X={out_x}, Y={out_y}")
            lb = controls.listbox
            idx = view.selected_idx
            if 0 <= idx < lb.size():
                lb.delete(idx)
                lb.insert(idx, _format_layer_row(idx))
                lb.selection_set(idx)

    def _on_render(*_args: object) -> None:
        if syncing_controls or view.selected_idx is None:
            return
        view.render_layer(view.selected_idx, scale_var.get(), opacity_var.get())
        layer = view.selected_layer
        if layer is not None:
            out_x, out_y = view.layer_final_coords(layer)
            out_w = max(16, int(round(FINAL_W * (layer.scale / 100.0))) & ~1)
            scale_lbl_var.set(f"{layer.scale:.0f}% ({out_w} px)")
            opacity_lbl_var.set(f"{layer.opacity_pct:.0f}%")
            coords_var.set(f"Позиція ({FINAL_W}×{FINAL_H}): X={out_x}, Y={out_y}")
            lb = controls.listbox
            idx = view.selected_idx
            if 0 <= idx < lb.size():
                lb.delete(idx)
                lb.insert(idx, _format_layer_row(idx))
                lb.selection_set(idx)

    def _select_index(idx: int) -> None:
        view.select_layer(idx)
        _refresh_listbox()
        _refresh_controls_state()

    def _on_list_select() -> None:
        sel = controls.listbox.curselection()
        if not sel:
            return
        idx = int(sel[0])
        if idx != view.selected_idx:
            view.select_layer(idx)
            _refresh_controls_state()

    def _add_files() -> None:
        chosen = filedialog.askopenfilenames(
            parent=win,
            title="Додати один або кілька логотипів",
            filetypes=_IMG_TYPES,
        )
        if not chosen:
            return
        for file_str in chosen:
            p = Path(file_str)
            x, y = default_logo_position(len(view.layers))
            try:
                view.add_layer(p, x, y, DEFAULT_LOGO_SCALE, DEFAULT_LOGO_OPACITY * 100.0)
            except Exception as err:
                messagebox.showerror("Не вдалося відкрити логотип", f"{p}\n\n{err}", parent=win)
        _refresh_listbox()
        _refresh_controls_state()

    def _replace_file() -> None:
        if view.selected_idx is None:
            return
        chosen = filedialog.askopenfilename(
            parent=win,
            title="Замінити файл вибраного логотипу",
            filetypes=_IMG_TYPES,
        )
        if not chosen:
            return
        p = Path(chosen)
        try:
            view.replace_layer_file(view.selected_idx, p)
        except Exception as err:
            messagebox.showerror("Не вдалося відкрити логотип", f"{p}\n\n{err}", parent=win)
            return
        _refresh_listbox()
        _refresh_controls_state()

    def _remove_selected() -> None:
        if view.selected_idx is None:
            return
        view.remove_layer(view.selected_idx)
        _refresh_listbox()
        _refresh_controls_state()

    def _move_order(delta: int) -> None:
        if view.selected_idx is None:
            return
        new_idx = view.move_layer_order(view.selected_idx, delta)
        if new_idx is not None:
            _refresh_listbox()
            _refresh_controls_state()

    def _apply() -> None:
        new_logos: list[LogoConfig] = []
        for layer in view.layers:
            view.clamp_layer_pos(layer)
            new_logos.append(
                LogoConfig(
                    file=str(layer.path),
                    x=round(layer.x / CANVAS_W, 4),
                    y=round(layer.y / CANVAS_H, 4),
                    scale=round(layer.scale, 2),
                    opacity=round(layer.opacity_pct / 100.0, 3),
                )
            )
        form.logos = new_logos
        sync_form_logo_display(form)
        form.use_logo.set(bool(new_logos))
        on_applied(form)
        win.destroy()

    bind_canvas_interactions(
        view,
        scale_var,
        on_select=_select_index,
        on_move=_sync_after_move,
        on_scale=_on_render,
    )
    controls = build_logo_controls(
        frame,
        scale_var=scale_var,
        opacity_var=opacity_var,
        scale_lbl_var=scale_lbl_var,
        opacity_lbl_var=opacity_lbl_var,
        coords_var=coords_var,
        on_select_list=_on_list_select,
        on_add_files=_add_files,
        on_replace_file=_replace_file,
        on_remove=_remove_selected,
        on_move_up=lambda: _move_order(-1),
        on_move_down=lambda: _move_order(1),
        on_render=_on_render,
        on_snap=lambda code: (view.snap_selected(code), _sync_after_move()),
        on_reload_bg=lambda: view.load_bg_frame(find_clip_fn(form)),
        on_apply=_apply,
        on_cancel=win.destroy,
    )
    win.bind("<Delete>", lambda _e: _remove_selected())

    view.load_bg_frame(find_clip_fn(form))
    for lg in initial_configs:
        try:
            view.add_layer(Path(lg.file), lg.x, lg.y, lg.scale, lg.opacity * 100.0)
        except Exception as err:
            messagebox.showerror("Не вдалося відкрити логотип", f"{lg.file}\n\n{err}", parent=win)

    if not view.layers:
        win.destroy()
        return

    view.select_layer(0)
    _refresh_listbox()
    _refresh_controls_state()

    win.update_idletasks()
    px = root.winfo_rootx() + max(0, (root.winfo_width() - win.winfo_width()) // 2)
    py = root.winfo_rooty() + max(0, (root.winfo_height() - win.winfo_height()) // 2)
    win.geometry(f"+{px}+{py}")
