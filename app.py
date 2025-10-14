import tkinter as tk
from ui.main_window import MainWindow

def start():
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()

if __name__ == "__main__":
    start()
