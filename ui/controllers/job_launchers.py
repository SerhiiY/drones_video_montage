"""Запуск фонових задач генерації прев'ю та фінальної збірки монтажу."""

from pathlib import Path
from tkinter import messagebox

from core.config import DEFAULT_PREFIX, DEFAULT_PREVIEW_DIR
from core.montage import run_montage_job
from core.preview import run_preview_job
from ui.controllers.job_validators import (
    extract_montage_params,
    parse_nonneg_float,
    validate_raw_dirs,
)
from ui.models import MontageForm


def start_preview(app) -> None:
    try:
        raw_dirs = validate_raw_dirs(app.pv_raw_var.get(), "Вихідні файли")
        preview_dir = Path(app.pv_out_var.get().strip() or DEFAULT_PREVIEW_DIR)
        prefix = app.pv_prefix_var.get().strip() or DEFAULT_PREFIX
        num_batches = int(app.pv_batches_var.get().strip())
        if num_batches < 1:
            raise ValueError("Кількість пачок прев'ю має бути >= 1.")
        trim_end = parse_nonneg_float(app.pv_trim_end_var.get(), "Обрізка кінця", min_val=0.0)
        recursive = app.pv_recursive_var.get()
        interleave = app.pv_interleave_var.get()
    except ValueError as err:
        messagebox.showerror("Перевірте параметри", str(err))
        return

    app._append_log("=== ЗАПУСК ГЕНЕРАЦІЇ ПРЕВ'Ю ===")

    def _job() -> None:
        created = run_preview_job(
            raw_dir=raw_dirs,
            preview_dir=preview_dir,
            num_batches=num_batches,
            prefix=prefix,
            recursive=recursive,
            trim_end=trim_end,
            interleave=interleave,
            log=app._append_log,
            progress_cb=app.runner.set_progress,
            cancel_event=app.runner.cancel_event,
        )
        app.root.after(
            0,
            lambda: messagebox.showinfo(
                "Готово",
                f"Прев'ю створено ({len(created)} файл(ів)) у папці:\n{preview_dir.resolve()}",
            ),
        )

    app.runner.run(_job)


def start_montage(app, form: MontageForm) -> None:
    try:
        params = extract_montage_params(app, form)
    except ValueError as err:
        messagebox.showerror("Перевірте параметри", str(err))
        return

    mode_label = "РУЧНИЙ" if form.is_manual else "ШІ"
    app._append_log(f"=== ЗАПУСК ЗБІРКИ МОНТАЖУ ({mode_label}) ===")

    def _job() -> None:
        result_path = run_montage_job(
            **params,
            log=app._append_log,
            progress_cb=app.runner.set_progress,
            cancel_event=app.runner.cancel_event,
        )
        app.root.after(
            0,
            lambda: messagebox.showinfo(
                "Готово",
                f"Фінальний монтаж зібрано:\n{result_path.resolve()}",
            ),
        )

    app.runner.run(_job)
