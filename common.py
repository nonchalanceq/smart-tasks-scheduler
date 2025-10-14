import tkinter as tk
from tkinter import messagebox  # нужен в стилях при желании
import logging
from logging.handlers import RotatingFileHandler

logger = logging.getLogger("smart_scheduler")
logger.setLevel(logging.INFO)
_handler = RotatingFileHandler("app.log", maxBytes=300_000, backupCount=3, encoding="utf-8")
_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
logger.addHandler(_handler)

CHECK, CROSS = "✓", "✗"

def lock_and_center(win, width, height, title=None):
    if title:
        win.title(title)
    win.update_idletasks()
    x = (win.winfo_screenwidth() // 2) - (width // 2)
    y = (win.winfo_screenheight() // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")
    win.minsize(width, height)
    win.maxsize(width, height)
    win.resizable(False, False)

def set_widget_styles(widget):
    bg_main   = "#f2ede9"
    btn_bg    = "#EBD8C3"
    btn_bg_a  = "#E3C9AA"
    btn_fg    = "#2B2118"
    label_fg  = "#4A3728"
    entry_bg  = "#FFFFFF"
    entry_fg  = "#2B2118"
    focus_ac  = "#D4B48C"
    table_bg  = "#FFFDF9"

    widget.configure(bg=bg_main)

    widget.option_add("*Background", bg_main)
    widget.option_add("*Frame.Background", bg_main)
    widget.option_add("*Message.Background", bg_main)

    widget.option_add("*Label.Background", bg_main)
    widget.option_add("*Label.Foreground", label_fg)
    widget.option_add("*Label.Font", ("Verdana", 12))

    widget.option_add("*Button.Background", btn_bg)
    widget.option_add("*Button.Foreground", btn_fg)
    widget.option_add("*Button.ActiveBackground", btn_bg_a)
    widget.option_add("*Button.ActiveForeground", btn_fg)
    widget.option_add("*Button.Font", ("Verdana", 11, "bold"))
    widget.option_add("*Button.Relief", "raised")
    widget.option_add("*Button.BorderWidth", 1)

    widget.option_add("*Entry.Background", entry_bg)
    widget.option_add("*Entry.Foreground", entry_fg)
    widget.option_add("*Entry.Font", ("Verdana", 11))
    widget.option_add("*Entry.Relief", "solid")
    widget.option_add("*Entry.BorderWidth", 1)
    widget.option_add("*Entry.HighlightThickness", 1)
    widget.option_add("*Entry.HighlightColor", focus_ac)
    widget.option_add("*Entry.HighlightBackground", focus_ac)

    try:
        import tkinter.ttk as _ttk
        style = _ttk.Style(widget)

        style.theme_use("clam")
        style.configure("Treeview",
                        background=table_bg,
                        fieldbackground=table_bg,
                        foreground=entry_fg,
                        rowheight=24,
                        bordercolor="#E7D8C9")
        style.configure("Treeview.Heading",
                        background="#E7D8C9",
                        foreground=entry_fg)
        style.map("Treeview",
                  background=[("selected", "#E6CBA8")])
        style.configure("TCombobox",
                        fieldbackground=entry_bg,
                        background=btn_bg,
                        foreground=entry_fg,
                        arrowcolor=entry_fg)
    except Exception:
        pass
