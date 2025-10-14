import tkinter as tk
from tkinter import messagebox
from db import Database
from common import set_widget_styles, lock_and_center, logger
from .tasks import TaskWindow

class RegistrationWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel()
        self.window.transient(self.parent)
        self.window.grab_set()
        self.window.lift()
        self.window.focus_force()
        set_widget_styles(self.window)
        lock_and_center(self.window, 380, 260, "Sign Up")

        self.db = Database()

        form = tk.Frame(self.window, bg=self.window["bg"])
        form.pack(expand=True, fill="x")

        self.username_label = tk.Label(form, text='Username')
        self.username_label.grid(row=0, column=0, sticky="w", padx=24, pady=(18, 6))
        self.username_entry = tk.Entry(form)
        self.username_entry.grid(row=1, column=0, sticky="we", padx=24)

        self.password_label = tk.Label(form, text='Password')
        self.password_label.grid(row=2, column=0, sticky="w", padx=24, pady=(12, 6))
        self.password_entry = tk.Entry(form, show="*")
        self.password_entry.grid(row=3, column=0, sticky="we", padx=24)

        btns = tk.Frame(form, bg=self.window["bg"])
        btns.grid(row=4, column=0, pady=16)
        self.registration_button = tk.Button(btns, text='Sign Up', width=16, command=self.get_registration)
        self.registration_button.pack(side="left", padx=6)
        self.exit_button = tk.Button(btns, text='Close', width=10, command=self.exit)
        self.exit_button.pack(side="left", padx=6)

        form.grid_columnconfigure(0, weight=1)

    def get_registration(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username and password:
            check = self.db.check_login_in_bd(username)
            if not check:
                self.db.registration_in_bd(username, password)
                messagebox.showinfo('Information','Signed up successfully!')
                logger.info("Registered user '%s'", username)
                self.window.destroy()
            else:
                messagebox.showwarning('Warning','This username already exists!')
                username = None
                password = None
                return
        else:
            messagebox.showwarning('Warning', 'Please enter a username and password.')

    def exit(self):
        self.window.destroy()


class AuthorizationWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel()
        self.db = Database()
        set_widget_styles(self.window)
        self.window.transient(self.parent)
        self.window.grab_set()
        self.window.lift()
        self.window.focus_force()
        lock_and_center(self.window, 380, 260, "Log In")

        form = tk.Frame(self.window, bg=self.window["bg"])
        form.pack(expand=True, fill="x")

        self.username_label = tk.Label(form, text='Username')
        self.username_label.grid(row=0, column=0, sticky="w", padx=24, pady=(18, 6))
        self.username_entry = tk.Entry(form)
        self.username_entry.grid(row=1, column=0, sticky="we", padx=24)

        self.password_label = tk.Label(form, text='Password')
        self.password_label.grid(row=2, column=0, sticky="w", padx=24, pady=(12, 6))
        self.password_entry = tk.Entry(form, show="*")
        self.password_entry.grid(row=3, column=0, sticky="we", padx=24)

        btns = tk.Frame(form, bg=self.window["bg"])
        btns.grid(row=4, column=0, pady=16)
        self.authorization_button = tk.Button(btns, text='Log In', width=16, command=self.get_authorization)
        self.authorization_button.pack(side="left", padx=6)
        self.exit_button = tk.Button(btns, text='Close', width=10, command=self.exit)
        self.exit_button.pack(side="left", padx=6)

        form.grid_columnconfigure(0, weight=1)

    def get_authorization(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username and password:
            check_username = self.db.check_login_in_bd(username)
            if check_username:
                check_password = self.db.check_password_in_bd(username,password)
                if check_password:
                    messagebox.showinfo('Information', 'Logged in successfully!')
                    logger.info("Authorization user '%s'", username)
                    self.window.destroy()
                    TaskWindow(self.parent, self.db)
                else:
                    messagebox.showwarning('Warning','Incorrect password.')
            else:
                messagebox.showwarning('Warning', "This username doesn't exist.")
                username = None
                password = None
                return
        else:
            messagebox.showwarning('Warning', 'Please enter a username and password.')

    def exit(self):
        self.window.destroy()
