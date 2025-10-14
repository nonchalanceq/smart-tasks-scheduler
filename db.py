
import sqlite3
import logging
from pathlib import Path

logger = logging.getLogger("smart_scheduler")

DB_PATH = Path(__file__).resolve().with_name("users.db")

class Database:
    def __init__(self, path: Path | str = DB_PATH):
        self.conn = sqlite3.connect(str(path))
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON;")
        self.create_table()
        self.user_id = None

    def create_table(self):
        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username
            ON users(username);

        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            users_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL CHECK (priority IN ('Low','Medium','High')),
            status INTEGER NOT NULL DEFAULT 0,
            due_date TEXT NOT NULL,
            FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """)
        self.conn.commit()

    def check_login_in_bd(self, username):
        self.cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        return self.cursor.fetchone()

    def registration_in_bd(self, username, password):
        self.cursor.execute('INSERT INTO users (username, password) VALUES (?,?)', (username, password))
        self.conn.commit()

    def check_password_in_bd(self, username, password):
        self.cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
        check = self.cursor.fetchone()
        if check:
            id_ = self.cursor.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
            self.user_id = id_[0]
        return check

    def show_all_tasks_in_bd(self):
        self.cursor.execute(
            'SELECT id, title, description, priority, status, due_date FROM tasks WHERE users_id = ?',
            (self.user_id,)
        )
        return self.cursor.fetchall()

    def add_task_in_bd(self, title, description, priority, due_date):
        self.cursor.execute(
            'INSERT INTO tasks(users_id, title, description, priority, status, due_date) VALUES(?,?,?,?,?,?)',
            (self.user_id, title, description, priority, 0, due_date)
        )
        self.conn.commit()

    def delete_task_in_bd(self, task_id):
        self.cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        self.conn.commit()

    def update_task_column_in_bd(self, task_id, column_name, new_value):
        allowed = {
            'title': 'title',
            'description': 'description',
            'priority': 'priority',
            'status': 'status',
            'due_date': 'due_date'
        }
        if column_name not in allowed:
            raise ValueError("Unsupported column")
        self.cursor.execute(
            f'UPDATE tasks SET {allowed[column_name]} = ? WHERE id = ?',
            (new_value, task_id)
        )
        self.conn.commit()
        logger.info("Update task_id=%s: set %s = %s", task_id, column_name, new_value)

    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
