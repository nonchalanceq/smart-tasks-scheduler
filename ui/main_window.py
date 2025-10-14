import tkinter as tk
from common import set_widget_styles, lock_and_center
from .auth import RegistrationWindow, AuthorizationWindow

class MainWindow:
    def __init__(self,root):
        self.root = root
        set_widget_styles(root)
        lock_and_center(self.root, 420, 320, "Smart Task Scheduler")

        container = tk.Frame(root, bg=root["bg"])
        container.pack(expand=True)

        self.main_label = tk.Label(container, text="Welcome to Smart Task Scheduler!", font=("Verdana", 14, "bold"))
        self.main_label.pack(pady=(0, 10))

        btn_w = 22

        self.registration_button = tk.Button(container, text="Sign Up", width=btn_w, command=self.get_registration)
        self.authorization_button = tk.Button(container, text="Log In", width=btn_w,
                                              command=self.get_authorization)
        self.exit_button = tk.Button(container, text="Exit", width=btn_w, command=self.exit)

        self.registration_button.pack(pady=6)
        self.authorization_button.pack(pady=6)
        self.exit_button.pack(pady=6)

    def get_registration(self):
        RegistrationWindow(self.root)

    def get_authorization(self):
        AuthorizationWindow(self.root)

    def exit(self):
        self.root.destroy()
