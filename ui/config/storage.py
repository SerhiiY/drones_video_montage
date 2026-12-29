"""Читання, запис та скидання файлу montage_config.json."""

import json
from tkinter import messagebox

from core.config import CONFIG_FILE
from ui.config.defaults import apply_auto_defaults
from ui.config.form_io import apply_form_config, collect_form_config


def save_app_config(app) -> None:
    data = {
        "active_mode": app.mode_notebook.index(app.mode_notebook.select()),
        "active_tab": app.ai_notebook.index(app.ai_notebook.select()),
        "preview": {
            "raw_dir": app.pv_raw_var.get(),
            "recursive": app.pv_recursive_var.get(),
            "num_batches": app.pv_batches_var.get(),
            "trim_end": app.pv_trim_end_var.get(),
            "out_dir": app.pv_out_var.get(),
            "prefix": app.pv_prefix_var.get(),
            "interleave": app.pv_interleave_var.get(),
        },
        "prompt": {
            "target_dur": app.pr_target_dur_var.get(),
            "mode_idx": app.pr_mode_combo.current(),
            "extra": app.pr_extra_var.get(),
        },
        "montage": collect_form_config(app.ai_form),
        "manual": collect_form_config(app.manual_form),
    }
    try:
        CONFIG_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        app.cfg_hint_label.config(text="Збережено")
        app.status_var.set(f"Налаштування збережено у {CONFIG_FILE.name}.")
        app._append_log(f"[КОНФІГ] Налаштування збережено: {CONFIG_FILE}")
    except Exception as err:
        messagebox.showerror("Помилка збереження", f"Не вдалося зберегти конфіг:\n{err}")


def load_app_config(app) -> None:
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception as err:
        app._append_log(f"[КОНФІГ] Помилка читання {CONFIG_FILE.name}: {err}")
        return

    pv = data.get("preview", {})
    for key, var, cast in (
        ("raw_dir", app.pv_raw_var, str),
        ("recursive", app.pv_recursive_var, bool),
        ("num_batches", app.pv_batches_var, str),
        ("trim_end", app.pv_trim_end_var, str),
        ("out_dir", app.pv_out_var, str),
        ("prefix", app.pv_prefix_var, str),
        ("interleave", app.pv_interleave_var, bool),
    ):
        if key in pv:
            var.set(cast(pv[key]))

    pr = data.get("prompt", {})
    if "target_dur" in pr:
        app.pr_target_dur_var.set(str(pr["target_dur"]))
    if "mode_idx" in pr and isinstance(pr["mode_idx"], int) and pr["mode_idx"] in (0, 1):
        app.pr_mode_combo.current(pr["mode_idx"])
    if "extra" in pr:
        app.pr_extra_var.set(str(pr["extra"]))

    mt = data.get("montage", {})
    apply_form_config(app, app.ai_form, mt)

    if "manual" in data and isinstance(data["manual"], dict):
        apply_form_config(app, app.manual_form, data["manual"])
    elif mt:
        apply_form_config(app, app.manual_form, mt, media_only=True)

    tab_idx = data.get("active_tab")
    if isinstance(tab_idx, int) and 0 <= tab_idx < app.ai_notebook.index("end"):
        app.ai_notebook.select(tab_idx)
    mode_idx = data.get("active_mode")
    if isinstance(mode_idx, int) and 0 <= mode_idx < app.mode_notebook.index("end"):
        app.mode_notebook.select(mode_idx)

    app._refresh_preview_stats(update_batches=False)
    app._refresh_prompt()
    app.cfg_hint_label.config(text=f"Конфіг: {CONFIG_FILE.name}")


def reset_app_config(app) -> None:
    if not messagebox.askyesno(
        "Скидання налаштувань",
        "Скинути всі поля до значень за замовчуванням і видалити збережений конфіг?",
    ):
        return
    if CONFIG_FILE.exists():
        try:
            CONFIG_FILE.unlink()
        except OSError:
            pass
    apply_auto_defaults(app)
    app.cfg_hint_label.config(text="Скинуто")
    app.status_var.set("Налаштування скинуто до значень за замовчуванням.")
    app._append_log("[КОНФІГ] Налаштування скинуто до значень за замовчуванням.")
