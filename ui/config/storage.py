"""Читання, запис, вибір та скидання конфігів у папці montage_configs."""

import json
from pathlib import Path
from tkinter import messagebox, simpledialog

from core.config import CONFIG_FILE, CONFIGS_DIR, DEFAULT_CONFIG_NAME, TIMECODES_DIR
from core.paths import ensure_named_file_in_dir, is_path_within, list_files_in_dir
from ui.config.defaults import apply_auto_defaults
from ui.config.form_io import apply_form_config, collect_form_config


def get_active_config_path(app) -> Path:
    path = getattr(app, "active_config_path", None)
    if isinstance(path, Path) and is_path_within(path, CONFIGS_DIR):
        return path
    return CONFIGS_DIR / DEFAULT_CONFIG_NAME


def list_config_files() -> list[Path]:
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    return list_files_in_dir(CONFIGS_DIR, ".json")


def refresh_config_list(app, select_name: str | None = None) -> None:
    files = list_config_files()
    names = [p.name for p in files]
    combo = getattr(app, "cfg_combo", None)
    if combo is None:
        return
    combo["values"] = names

    target = select_name
    if target is None:
        active = get_active_config_path(app)
        if active.name in names:
            target = active.name
        elif names:
            target = names[0]

    if target and target in names:
        app.cfg_var.set(target)
    elif target:
        app.cfg_var.set(target)
    else:
        app.cfg_var.set("")


def _collect_app_config_data(app) -> dict:
    return {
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


def save_app_config(app, target_path: Path | None = None) -> bool:
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    path = target_path if target_path is not None else get_active_config_path(app)
    if not is_path_within(path, CONFIGS_DIR):
        messagebox.showerror(
            "Неприпустима папка",
            f"Конфіги дозволено зберігати лише в папці:\n{CONFIGS_DIR}",
        )
        return False

    data = _collect_app_config_data(app)
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        app.active_config_path = path
        refresh_config_list(app, select_name=path.name)
        app.cfg_hint_label.config(text="Збережено")
        app.status_var.set(f"Налаштування збережено у {CONFIGS_DIR.name}/{path.name}.")
        app._append_log(f"[КОНФІГ] Налаштування збережено: {path}")
        return True
    except Exception as err:
        messagebox.showerror("Помилка збереження", f"Не вдалося зберегти конфіг:\n{err}")
        return False


def create_app_config(app) -> None:
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    raw_name = simpledialog.askstring(
        "Новий конфіг",
        f"Введіть назву нового конфігу (збережеться у {CONFIGS_DIR.name}/):",
        parent=app.root,
    )
    if raw_name is None:
        return
    try:
        target = ensure_named_file_in_dir(raw_name, CONFIGS_DIR, ".json")
    except ValueError as err:
        messagebox.showerror("Некоректна назва", str(err))
        return

    if target.exists() and not messagebox.askyesno(
        "Конфіг уже існує",
        f"Файл {target.name} уже існує в {CONFIGS_DIR.name}/.\nПерезаписати його поточними налаштуваннями?",
    ):
        return

    save_app_config(app, target_path=target)


def select_app_config(app, filename: str) -> None:
    name = filename.strip()
    if not name:
        return
    try:
        path = ensure_named_file_in_dir(name, CONFIGS_DIR, ".json")
    except ValueError as err:
        messagebox.showerror("Некоректна назва", str(err))
        refresh_config_list(app)
        return
    if not path.is_file():
        messagebox.showwarning("Не знайдено", f"Файл конфігу не знайдено:\n{path}")
        refresh_config_list(app)
        return
    load_app_config(app, config_path=path)


def load_app_config(app, config_path: Path | None = None) -> None:
    path = config_path if config_path is not None else get_active_config_path(app)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as err:
        app._append_log(f"[КОНФІГ] Помилка читання {path.name}: {err}")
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

    if is_path_within(path, CONFIGS_DIR):
        app.active_config_path = path
        refresh_config_list(app, select_name=path.name)
        app.cfg_hint_label.config(text=f"Конфіг: {path.name}")
    else:
        app.active_config_path = CONFIGS_DIR / DEFAULT_CONFIG_NAME
        refresh_config_list(app)
        app.cfg_hint_label.config(text=f"Завантажено: {path.name} (збереження у {CONFIGS_DIR.name}/)")

    app._refresh_preview_stats(update_batches=False)
    app._refresh_prompt()


def load_initial_config(app) -> None:
    """Створює робочі папки montage_configs і timecodes та завантажує стартовий конфіг."""
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    TIMECODES_DIR.mkdir(parents=True, exist_ok=True)

    files = list_config_files()
    if files:
        default_path = CONFIGS_DIR / DEFAULT_CONFIG_NAME
        target = default_path if default_path in files else files[0]
        load_app_config(app, config_path=target)
    elif CONFIG_FILE.exists():
        load_app_config(app, config_path=CONFIG_FILE)
    else:
        app.active_config_path = CONFIGS_DIR / DEFAULT_CONFIG_NAME
        refresh_config_list(app)


def reset_app_config(app) -> None:
    active = get_active_config_path(app)
    if not messagebox.askyesno(
        "Скидання налаштувань",
        f"Скинути всі поля до значень за замовчуванням і видалити конфіг {active.name}?",
    ):
        return
    if is_path_within(active, CONFIGS_DIR) and active.exists():
        try:
            active.unlink()
        except OSError:
            pass
    apply_auto_defaults(app)
    refresh_config_list(app)
    app.cfg_hint_label.config(text="Скинуто")
    app.status_var.set("Налаштування скинуто до значень за замовчуванням.")
    app._append_log("[КОНФІГ] Налаштування скинуто до значень за замовчуванням.")
