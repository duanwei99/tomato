
import sqlite3
import datetime

class Task:
    def __init__(self, name, task_type, estimated_time=0, is_completed=False, id=None):
        self.id = id
        self.name = name
        self.task_type = task_type  # "short" or "long"
        self.estimated_time = estimated_time  # in minutes
        self.is_completed = is_completed

    def __repr__(self):
        return f"Task(ID: {self.id}, Name: {self.name}, Type: {self.task_type}, Est. Time: {self.estimated_time}min, Completed: {self.is_completed})"


class TaskManager:
    def __init__(self, db_name="tasks.db"):
        self.db_name = db_name
        self._create_table()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _create_table(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                task_type TEXT NOT NULL,
                estimated_time INTEGER,
                is_completed BOOLEAN
            )
        """)
        conn.commit()
        conn.close()

    def add_task(self, name, task_type, estimated_time=0):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (name, task_type, estimated_time, is_completed) VALUES (?, ?, ?, ?)",
            (name, task_type, estimated_time, False),
        )
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return Task(name, task_type, estimated_time, False, task_id)

    def get_next_task(self, task_type=None):
        conn = self._get_connection()
        cursor = conn.cursor()
        query = "SELECT id, name, task_type, estimated_time, is_completed FROM tasks WHERE is_completed = 0"
        params = []
        if task_type:
            query += " AND task_type = ?"
            params.append(task_type)
        query += " ORDER BY id ASC LIMIT 1"

        cursor.execute(query, params)
        row = cursor.fetchone()
        conn.close()
        if row:
            return Task(row[1], row[2], row[3], bool(row[4]), row[0])
        return None

    def complete_task(self, task_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET is_completed = 1 WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()

    def get_all_tasks(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, task_type, estimated_time, is_completed FROM tasks ORDER BY id ASC")
        rows = cursor.fetchall()
        conn.close()
        return [Task(row[1], row[2], row[3], bool(row[4]), row[0]) for row in rows]

    def delete_task(self, task_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()

    def update_task_estimated_time(self, task_id, estimated_time):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET estimated_time = ? WHERE id = ?", (estimated_time, task_id,))
        conn.commit()
        conn.close()

    def update_task(self, task_id, name, task_type, estimated_time):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE tasks SET name = ?, task_type = ?, estimated_time = ? WHERE id = ?",
            (name, task_type, estimated_time, task_id),
        )
        conn.commit()
        conn.close() 