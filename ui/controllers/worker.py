"""Фонове виконання задач FFmpeg, логування, прогрес-бар і скасування."""

import threading
import tkinter as tk
from tkinter import messagebox

from core.ffmpeg_utils import CancelledError


class JobRunner:
    """Керує фоновим потоком, журналом та станом кнопок під час рендеру."""

    def __init__(self, app) -> None:
        self.app = app
        self.cancel_event = threading.Event()
        self.worker_thread: threading.Thread | None = None

    def append_log(self, text: str) -> None:
        def _do() -> None:
            box = self.app.log_box
            box.config(state=tk.NORMAL)
            box.insert(tk.END, text + "\n")
            box.see(tk.END)
            box.config(state=tk.DISABLED)

        self.app.root.after(0, _do)

    def clear_log(self) -> None:
        box = self.app.log_box
        box.config(state=tk.NORMAL)
        box.delete("1.0", tk.END)
        box.config(state=tk.DISABLED)

    def set_progress(self, done: int, total: int, status: str) -> None:
        def _do() -> None:
            self.app.progress["value"] = (done / total * 100.0) if total > 0 else 0.0
            self.app.status_var.set(status)

        self.app.root.after(0, _do)

    def set_running(self, running: bool) -> None:
        def _do() -> None:
            state = tk.DISABLED if running else tk.NORMAL
            self.app.btn_start_preview.config(state=state)
            if self.app.ai_form.btn_start:
                self.app.ai_form.btn_start.config(state=state)
            if self.app.manual_form.btn_start:
                self.app.manual_form.btn_start.config(state=state)
            if self.app.manual_form.btn_gen_list:
                self.app.manual_form.btn_gen_list.config(state=state)
            self.app.btn_cancel.config(state=tk.NORMAL if running else tk.DISABLED)
            if not running:
                self.cancel_event.clear()

        self.app.root.after(0, _do)

    def cancel(self) -> None:
        if self.worker_thread and self.worker_thread.is_alive():
            self.cancel_event.set()
            self.app.status_var.set("Зупинка... дочекайтеся завершення поточного кроку.")
            self.app.btn_cancel.config(state=tk.DISABLED)

    def run(self, target_fn) -> None:
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Виконується задача", "Дочекайтеся завершення поточної операції.")
            return

        self.cancel_event.clear()
        self.set_running(True)
        self.set_progress(0, 100, "Запуск...")

        def _wrapper() -> None:
            try:
                target_fn()
            except CancelledError:
                self.append_log("\n[СКАСОВАНО] Операцію зупинено користувачем.")
                self.set_progress(0, 100, "Зупинено користувачем.")
            except Exception as err:
                self.append_log(f"\n[ПОМИЛКА] {err}")
                self.set_progress(0, 100, "Завершено з помилкою.")
                self.app.root.after(0, lambda: messagebox.showerror("Помилка", str(err)))
            finally:
                self.set_running(False)

        self.worker_thread = threading.Thread(target=_wrapper, daemon=True)
        self.worker_thread.start()
