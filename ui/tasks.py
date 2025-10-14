import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkcalendar import DateEntry, Calendar  # как у тебя
from common import set_widget_styles, lock_and_center, logger, CHECK, CROSS

class TaskWindow():
    COLUMN_MAP = {1: 'title', 2: 'description', 3: 'priority', 4: 'status', 5: 'due_date'}
    PRIORITIES = ["Low", "Medium", "High"]

    def __init__(self, parent, db):
        self.parent = parent
        self.window = tk.Toplevel()
        set_widget_styles(self.window)
        lock_and_center(self.window, 1024, 640, "Tasks")

        self.db = db

        frame = tk.Frame(self.window)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            frame,
            selectmode='browse',
            columns=('id','title','description','priority','status','due_date'),
            height=15, show='headings'
        )
        self.tree.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.heading('id', text='ID')
        self.tree.column('id', width=0, stretch=False)
        self.tree.heading('title', text='Title')
        self.tree.heading('description', text='Description')
        self.tree.heading('priority', text='Priority')
        self.tree.heading('status', text='Status')
        self.tree.heading('due_date', text='Due Date')
        self.tree.column('status', anchor='center', width=70)

        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<Return>", self.add_tasks)
        self.tree.bind("<Delete>", self.delete_task)

        btns = tk.Frame(self.window)
        btns.pack(pady=10, fill="x")

        for col in (0, 4):
            btns.grid_columnconfigure(col, weight=1)

        self.button_show = tk.Button(btns, text='Show Tasks', command=self.show_all_tasks)
        self.button_del = tk.Button(btns, text='Delete Selected', command=lambda: self.delete_task(None))

        self.button_show.grid(row=0, column=1, padx=8)
        tk.Frame(btns, width=16).grid(row=0, column=2)
        self.button_del.grid(row=0, column=3, padx=8)
        self.button_del.grid_remove()

        self.tasks_loaded = False
        self._picked_date = None
        self._editing_item = None
        self._editing_column = None
        self.new_task_id = None

        self._build_menu()

    # ===== Menu =====
    def _build_menu(self):
        menubar = tk.Menu(self.window)
        m_file = tk.Menu(menubar, tearoff=0)
        m_help = tk.Menu(menubar, tearoff=0)

        m_file.add_command(label="Log Out", command=self.window.destroy)
        m_file.add_command(label="Exit", command=self.parent.destroy)

        m_help.add_command(label="How to use", command=self._show_help)

        menubar.add_cascade(label="File", menu=m_file)
        menubar.add_cascade(label="Help", menu=m_help)
        self.window.config(menu=menubar)

    def _show_help(self):
        messagebox.showinfo(
            "How to use",
            "• Double-click a cell to edit it.\n"
            "• Press Enter to save the edited cell (Esc cancels).\n"
            "• Double-click the Status cell to toggle ✓/✗.\n"
            "• Bottom buttons: \"Show Tasks\" (load) and \"Delete Selected\" (remove).\n"
            "• To add a task: use the empty last row, fill all fields, then press Enter to save the whole new row.\n"
            "• Tip: edits are also saved when the editor loses focus.",
            parent=self.window
        )

    # ===== Editing =====
    def on_double_click(self, event):
        if not self.tasks_loaded:
            logger.warning("Edit blocked: tasks not loaded yet")
            return

        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return

        column_id = self.tree.identify_column(event.x)
        if column_id == '#5':
            self._toggle_status_by_row(row_id)
            return

        col_index = int(column_id[1:]) - 1
        x, y, w, h = self.tree.bbox(row_id, column_id)

        if row_id == self.new_task_id:
            self._edit_new_row(column_id, x, y, w, h)
            return

        self._editing_item = row_id
        self._editing_column = column_id

        values = self.tree.item(row_id, 'values')
        current_value = values[col_index]

        if column_id == '#2' or column_id == '#3':
            entry = tk.Entry(self.tree)
            entry.insert(0, current_value)
            entry.place(x=x, y=y, width=w, height=h)
            entry.focus()
            entry.bind("<Return>", lambda e, E=entry: self._save_edit_text(E))
            entry.bind("<FocusOut>", lambda e, E=entry: self._save_edit_text(E))
            entry.bind("<Escape>", lambda e, E=entry: (E.destroy(), "break"))

        elif column_id == '#4':  #priority
            cb = ttk.Combobox(self.tree, values=self.PRIORITIES, state="readonly")
            cb.set(current_value if current_value in self.PRIORITIES else self.PRIORITIES[0])
            cb.place(x=x, y=y, width=w, height=h)
            cb.focus()
            cb.bind("<<ComboboxSelected>>", lambda e, C=cb: self._save_edit_value(C.get(), widget=C))
            cb.bind("<Return>", lambda e, C=cb: self._save_edit_value(C.get(), widget=C))
            cb.bind("<FocusOut>", lambda e, C=cb: self._save_edit_value(C.get(), widget=C))
            cb.bind("<Escape>", lambda e, C=cb: (C.destroy(), "break"))

        elif column_id == '#6':  # due_date
            ax = self.tree.winfo_rootx() + x
            ay = self.tree.winfo_rooty() + y + h
            self._open_calendar_popup(ax, ay, current_value, new_row=False)
            return

    def _save_edit_text(self, entry_widget):
        new_value = entry_widget.get()
        entry_widget.destroy()
        self._save_to_tree_and_db(new_value)

    def _save_edit_value(self, value, widget=None, defer_destroy=False):
        if widget:
            try:
                if defer_destroy:
                    widget.after(0, widget.destroy)
                else:
                    widget.destroy()
            except:
                pass
        else:
            w = self.tree.focus_get()
            if w:
                try:
                    w.destroy()
                except:
                    pass
        self._save_to_tree_and_db(value)

    def _save_to_tree_and_db(self, new_value):
        index = int(self._editing_column[1:]) - 1
        values = list(self.tree.item(self._editing_item, 'values'))

        if not values[0]:
            messagebox.showwarning("Warning", "This is a new task. Fill in all fields and press Enter.")
            return "break"

        task_id = values[0]
        values[index] = new_value
        self.tree.item(self._editing_item, values=values)

        column_name = self.COLUMN_MAP[index]
        if column_name == 'status':
            new_value_db = self._char_to_status(new_value)
            self.db.update_task_column_in_bd(task_id, 'status', new_value_db)
        else:
            self.db.update_task_column_in_bd(task_id, column_name, new_value)

    # ===== Adding a new row =====
    def _commit_new_row(self, event=None):
        self.add_tasks(event)
        return "break"

    def _ensure_new_row(self):
        if not self.tasks_loaded:
            logger.warning("Attempted to add new row before tasks loaded")
            messagebox.showwarning("Warning", "Click \"Show Tasks\" first.")
            return
        if self.new_task_id and self.tree.exists(self.new_task_id):
            return
        self.new_task_id = self.tree.insert('', 'end', values=("", "", "", "", "", ""))

    def _edit_new_row(self, column_id, x, y, w, h):
        if column_id == '#2':
            self.title_entry = tk.Entry(self.tree)
            self.title_entry.place(x=x, y=y, width=w, height=h)
            self.title_entry.focus()
            self.title_entry.bind("<Return>", lambda e: self.add_tasks())
            self.title_entry.bind("<FocusOut>", lambda e: self.add_tasks(silent=True))
            self.title_entry.bind("<Escape>", lambda e: (self.title_entry.destroy(), "break"))

        elif column_id == '#3':
            self.description_entry = tk.Entry(self.tree)
            self.description_entry.place(x=x, y=y, width=w, height=h)
            self.description_entry.focus()
            self.description_entry.bind("<Return>", lambda e: self.add_tasks())
            self.description_entry.bind("<FocusOut>", lambda e: self.add_tasks(silent=True))
            self.description_entry.bind("<Escape>", lambda e: (self.description_entry.destroy(), "break"))

        elif column_id == '#4':
            self.combobox = ttk.Combobox(self.tree, values=self.PRIORITIES, state="readonly")
            self.combobox.place(x=x, y=y, width=w, height=h)
            self.combobox.focus()

            self.combobox.bind("<Return>", lambda e: self.add_tasks())
            self.combobox.bind("<FocusOut>", lambda e: self.add_tasks(silent=True))
            self.combobox.bind("<Escape>", lambda e: (self.combobox.destroy(), "break"))

        elif column_id == '#6':
            ax = self.tree.winfo_rootx() + x
            ay = self.tree.winfo_rooty() + y + h
            self._open_calendar_popup(ax, ay, "", new_row=True)
            return

    def add_tasks(self, event=None, *, silent=False):
        if not self.tasks_loaded:
            logger.warning("Add task blocked: tasks not loaded yet")
            if not silent:
                messagebox.showwarning("Warning", "Click \"Show Tasks\" first.")
            return "break"

        title = getattr(self, "title_entry", None).get() if hasattr(self, "title_entry") else ""
        description = getattr(self, "description_entry", None).get() if hasattr(self, "description_entry") else ""
        priority = getattr(self, "combobox", None).get() if hasattr(self, "combobox") else ""

        if hasattr(self, "_picked_date") and self._picked_date:
            due_date = self._picked_date
            self._picked_date = None
        elif hasattr(self, "calendar"):
            due_date = self.calendar.get_date().strftime("%Y-%m-%d")
        else:
            due_date = ""

        if not title or not description or priority not in self.PRIORITIES or not due_date:
            if silent:
                return "break"

            if not title: return messagebox.showwarning('Warning', 'Please enter a title.')
            if not description: return messagebox.showwarning('Warning', 'Please enter a description.')
            if priority not in self.PRIORITIES: return messagebox.showwarning('Warning', 'Please choose a priority.')
            if not due_date: return messagebox.showwarning('Warning', 'Please choose a due date.')

        for attr in ("title_entry", "description_entry", "combobox", "calendar"):
            if hasattr(self, attr):
                try:
                    getattr(self, attr).destroy()
                except:
                    pass
                delattr(self, attr)

        self.db.add_task_in_bd(title, description, priority, due_date)
        logger.info("Add task for user_id=%s: %s | %s | %s | %s",
                    self.db.user_id, title, description, priority, due_date)
        messagebox.showinfo('Information', 'Task added successfully!')
        self.show_all_tasks()
        self.tree.focus_set()
        return "break"

    # ===== Display / delete / status =====
    def _status_to_char(self, v):
        return CHECK if str(v) in ("1", "True", "true", CHECK) else CROSS

    def _char_to_status(self, ch):
        return 1 if (ch == CHECK or str(ch) in ("1", "True", "true")) else 0

    def _toggle_status_by_row(self, row_id):
        values = list(self.tree.item(row_id, 'values'))
        if not values or not values[0]:
            return
        current_char = self._status_to_char(values[4])
        new_char = CROSS if current_char == CHECK else CHECK
        values[4] = new_char
        self.tree.item(row_id, values=values)
        self.db.update_task_column_in_bd(values[0], 'status', self._char_to_status(new_char))
        logger.info("Toggle status task_id=%s -> %s", values[0], new_char)

    def show_all_tasks(self):
        logger.info("Show tasks for user_id=%s", self.db.user_id)
        self.clear_treeview()
        for id_, t, d, p, s, dd in self.db.show_all_tasks_in_bd():
            self.tree.insert('', tk.END, values=(id_, t, d, p, self._status_to_char(s), dd))
        self.tasks_loaded = True
        self.button_del.grid()
        self._ensure_new_row()

    def toggle_status(self, event):
        sel = self.tree.selection()
        if not sel: return
        item = sel[0]
        values = list(self.tree.item(item, 'values'))
        if not values[0]: return
        new_status = 0 if str(values[4]) in ("1","True","true","✓") else 1
        values[4] = new_status
        self.tree.item(item, values=values)
        self.db.update_task_column_in_bd(values[0], 'status', new_status)

    def clear_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def delete_task(self, event):
        if not self.tasks_loaded:
            logger.warning("Delete blocked: tasks not loaded yet")
            messagebox.showwarning('Warning', "Click \"Show Tasks\" first.")
            return
        selected = self.tree.selection()
        if not selected:
            logger.warning("Delete failed: nothing selected")
            return messagebox.showwarning('Warning', 'Please select a task to delete.')

        selected = self.tree.selection()
        if not selected:
            return messagebox.showwarning('Warning', 'Please select a task to delete.')
        item = selected[0]
        values = self.tree.item(item, 'values')
        task_id = values[0]
        if not task_id:
            self.tree.delete(item)
            self._ensure_new_row()
            return
        if messagebox.askyesno("Confirmation", f"Delete task {task_id}?"):
            self.db.delete_task_in_bd(task_id)
            self.tree.delete(item)
            messagebox.showinfo('Info', f"Task {task_id} deleted.")
            logger.info("Delete task_id=%s", task_id)

    # ===== Due Date =====
    def _open_calendar_popup(self, x_abs, y_abs, initial_value, *, new_row: bool):
        top = tk.Toplevel(self.window)
        top.transient(self.window)
        top.attributes("-topmost", True)
        top.resizable(False, False)

        sw, sh = top.winfo_screenwidth(), top.winfo_screenheight()
        cw, ch = 230, 240
        x_abs = max(0, min(x_abs, sw - cw))
        y_abs = max(0, min(y_abs, sh - ch))
        top.geometry(f"+{x_abs}+{y_abs}")

        cal = Calendar(top, selectmode="day", date_pattern="yyyy-mm-dd")
        try:
            if initial_value:
                cal.set_date(initial_value)
        except Exception:
            pass
        cal.pack()
        cal.focus_set()

        def commit(_=None):
            val = cal.get_date()
            top.destroy()
            if new_row:
                self._picked_date = val
                self.add_tasks()
            else:
                self._save_edit_value(val)

        def cancel(_=None):
            top.destroy()

        cal.bind("<<CalendarSelected>>", commit)
        top.bind("<Escape>", cancel)

        def _close_if_outside(ev):
            rx = ev.x_root - top.winfo_rootx()
            ry = ev.y_root - top.winfo_rooty()
            if not top.winfo_contains(rx, ry):
                cancel()

        self.window.bind("<Button-1>", _close_if_outside, add="+")
        top.bind("<Destroy>", lambda e: self.window.unbind("<Button-1>"))

        def _pick(_e=None):
            val = cal.get_date()
            top.destroy()
            if new_row:
                self._picked_date = val
                self.add_tasks()
            else:
                self._save_edit_value(val)

        def _cancel(_e=None):
            top.destroy()

        cal.bind("<<CalendarSelected>>", _pick)
        top.bind("<Escape>", _cancel)
