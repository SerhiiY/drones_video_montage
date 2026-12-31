"""Головне вікно MontageApp — побудова вкладок і подій вікна."""

import tkinter as tk
from tkinter import ttk

from core.config import CONFIGS_DIR, DEFAULT_CONFIG_NAME
from ui.app_actions import AppActionsMixin
from ui.config import (
    apply_auto_defaults,
    create_app_config,
    load_initial_config,
    reset_app_config,
    save_app_config,
    select_app_config,
)
from ui.controllers.worker import JobRunner
from ui.form_factory import create_montage_form
from ui.styles import setup_styles
from ui.tabs.bottom_panel import build_bottom_panel
from ui.tabs.montage import build_ai_montage_tab, build_manual_tab
from ui.tabs.preview_tab import build_preview_tab
from ui.tabs.prompt_tab import build_prompt_tab


class MontageApp(AppActionsMixin):
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Монтаж відео БПЛА")
        self.root.geometry("880x830")
        self.root.minsize(780, 700)

        self.runner = JobRunner(self)
        self._media_durations: dict[str, float] = {}
        self._log_visible = True
        self._last_focus_refresh = False
        self._pv_clips_count = 0
        self.active_config_path = CONFIGS_DIR / DEFAULT_CONFIG_NAME
        self.cfg_var = tk.StringVar()

        setup_styles()
        self._build_ui()
        apply_auto_defaults(self)
        load_initial_config(self)

        self.root.bind("<FocusIn>", self._on_root_focus_in)

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=(12, 10, 12, 10))
        main.pack(fill=tk.BOTH, expand=True)

        top_bar = ttk.Frame(main)
        top_bar.pack(fill=tk.X, pady=(0, 4))

        ttk.Label(top_bar, text="Конфіг:").pack(side=tk.LEFT, padx=(0, 6))
        self.cfg_combo = ttk.Combobox(
            top_bar, textvariable=self.cfg_var, state="readonly", width=26,
        )
        self.cfg_combo.pack(side=tk.LEFT)
        self.cfg_combo.bind(
            "<<ComboboxSelected>>",
            lambda _e: select_app_config(self, self.cfg_var.get()),
        )
        ttk.Button(
            top_bar, text="Додати...", style="Small.TButton",
            command=lambda: create_app_config(self),
        ).pack(side=tk.LEFT, padx=(6, 0))

        ttk.Button(
            top_bar, text="Скинути", style="Small.TButton",
            command=lambda: reset_app_config(self),
        ).pack(side=tk.RIGHT)
        ttk.Button(
            top_bar, text="Зберегти", style="Small.TButton",
            command=lambda: save_app_config(self),
        ).pack(side=tk.RIGHT, padx=(0, 6))
        self.cfg_hint_label = ttk.Label(top_bar, text="", style="Hint.TLabel")
        self.cfg_hint_label.pack(side=tk.RIGHT, padx=(0, 10))

        self.mode_notebook = ttk.Notebook(main)
        self.mode_notebook.pack(fill=tk.X, expand=False)
        self.tab_mode_ai = ttk.Frame(self.mode_notebook, padding=(6, 6, 6, 4))
        self.tab_mode_manual = ttk.Frame(self.mode_notebook, padding=(12, 10, 12, 8))
        self.mode_notebook.add(self.tab_mode_ai, text="  ШІ  ")
        self.mode_notebook.add(self.tab_mode_manual, text="  Ручний  ")

        self.ai_notebook = ttk.Notebook(self.tab_mode_ai)
        self.ai_notebook.pack(fill=tk.BOTH, expand=True)
        self.tab_preview = ttk.Frame(self.ai_notebook, padding=(12, 10, 12, 8))
        self.tab_prompt = ttk.Frame(self.ai_notebook, padding=(12, 10, 12, 8))
        self.tab_montage = ttk.Frame(self.ai_notebook, padding=(12, 10, 12, 8))
        self.ai_notebook.add(self.tab_preview, text="  1. Прев'ю  ")
        self.ai_notebook.add(self.tab_prompt, text="  2. Промпт  ")
        self.ai_notebook.add(self.tab_montage, text="  3. Монтаж  ")

        build_preview_tab(self, self.tab_preview)
        build_prompt_tab(self, self.tab_prompt)
        self.ai_form = create_montage_form(name="ai", is_manual=False)
        build_ai_montage_tab(self, self.tab_montage, self.ai_form)
        self.manual_form = create_montage_form(name="manual", is_manual=True)
        build_manual_tab(self, self.tab_mode_manual, self.manual_form)
        build_bottom_panel(self, main)

        self.ai_notebook.bind("<<NotebookTabChanged>>", self._on_ai_tab_changed)
        self.mode_notebook.bind("<<NotebookTabChanged>>", self._on_mode_tab_changed)

    def _toggle_log(self) -> None:
        if self._log_visible:
            self.log_box.pack_forget()
            self.btn_toggle_log.config(text="Показати")
        else:
            self.log_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
            self.btn_toggle_log.config(text="Згорнути")
        self._log_visible = not self._log_visible

    def _on_ai_tab_changed(self, _event=None) -> None:
        idx = self.ai_notebook.index(self.ai_notebook.select())
        if idx == 1:
            self._refresh_prompt()
        elif idx == 2:
            self._refresh_form_stats(self.ai_form)

    def _on_mode_tab_changed(self, _event=None) -> None:
        if self.mode_notebook.index(self.mode_notebook.select()) == 1:
            self._refresh_form_stats(self.manual_form)
        else:
            self._on_ai_tab_changed()

    def _on_root_focus_in(self, event) -> None:
        if event.widget is not self.root or self._last_focus_refresh:
            return
        self._last_focus_refresh = True
        self.root.after(250, lambda: setattr(self, "_last_focus_refresh", False))
        if self.mode_notebook.index(self.mode_notebook.select()) == 1:
            self._refresh_form_stats(self.manual_form)
        elif self.ai_notebook.index(self.ai_notebook.select()) == 2:
            self._refresh_form_stats(self.ai_form)


def main() -> None:
    root = tk.Tk()
    MontageApp(root)
    root.mainloop()
