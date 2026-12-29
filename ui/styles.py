"""Стилі, шрифти та відступи для вікна Tkinter — редагуйте зовнішній вигляд тут."""

from tkinter import ttk


def setup_styles() -> None:
    style = ttk.Style()
    for theme in ("vista", "xpnative", "clam"):
        if theme in style.theme_names():
            style.theme_use(theme)
            break

    style.configure("TLabel", font=("Segoe UI", 9))
    style.configure("Title.TLabel", font=("Segoe UI", 10, "bold"))
    style.configure("Hint.TLabel", font=("Segoe UI", 8), foreground="#666666")
    style.configure("Summary.TLabel", font=("Segoe UI", 11, "bold"), foreground="#1a1f26")
    style.configure("SummaryMeta.TLabel", font=("Segoe UI", 8, "bold"), foreground="#4b5563")
    style.configure("TButton", font=("Segoe UI", 9), padding=(8, 3))
    style.configure("Small.TButton", font=("Segoe UI", 8), padding=(6, 2))
    style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=(14, 5))
    style.configure("TCheckbutton", font=("Segoe UI", 9))
    style.configure("TNotebook.Tab", padding=(10, 4))
