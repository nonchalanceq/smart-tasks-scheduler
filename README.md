# Smart Task Scheduler (Tkinter)

A simple desktop app for managing tasks with sign-up/log-in, inline table editing, priorities, status toggles, and a calendar popup for due dates.  
Built with **Tkinter**, **ttk**, **tkcalendar**, and **SQLite**.

## Screenshots

<figure>
  <img src="docs/screenshots/main-window.png"
       alt="Main window with Sign Up / Log In / Exit buttons"
       width="800">
  <figcaption><strong>Main window.</strong> Welcome screen with Sign Up / Log In / Exit.</figcaption>
</figure>

<figure>
  <img src="docs/screenshots/tasks-window.png"
       alt="Tasks table with inline editing and calendar popup"
       width="800">
  <figcaption><strong>Tasks window.</strong> Inline editing, ✓/✗ status toggle, and date picker.</figcaption>
</figure>

## Features
- **Accounts:** Sign up and log in (stored in SQLite).
- **Tasks table:** Title, Description, Priority, Status (✓/✗), Due Date.
- **Inline editing:** Double-click a cell to edit. Press **Enter** to save, **Esc** to cancel.
- **Status toggle:** Double-click the *Status* cell to switch ✓/✗.
- **New task row:** An empty last row lets you add a task; fill all fields and press **Enter**.
- **Logging:** Rotating logs to `app.log`.


## Requirements
- Python **3.10+** (works fine with 3.13)
- `tkcalendar` (installed via `pip`)
- Tkinter:
  - **Windows/macOS:** ships with Python installers.
  - **Linux:** install system packages if needed:
    - Debian/Ubuntu: `sudo apt-get install python3-tk`
    - Fedora: `sudo dnf install python3-tkinter`

## Quick Start
```bash
# 1) Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the app from the project root
python app.py
```


## Usage
1. Show Tasks to load your tasks after logging in.
2. Edit in place: double-click any cell (Title, Description, Priority, Due Date).
3. Status: double-click the Status cell to toggle ✓/✗.
4. Add a task: use the last empty row, fill all fields, press Enter.
5. Delete: select a row and press Delete or use Delete Selected.


## Project Structure
````
smart-task-scheduler/
├─ app.py
├─ common.py
├─ db.py
├─ ui/
│ ├─ init.py
│ ├─ main_window.py
│ ├─ auth.py
│ └─ tasks.py
├─ requirements.txt
├─ LICENSE
└─ README.md
````


> **Important:** Always run the app from the project root (where `app.py` lives).  
> The UI package uses absolute imports like `from db import Database`.


