import sqlite3
import datetime
import os

DB_FILE = "tasks.db"

def init_db():
    """Initializes the database with required tables."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Tasks Table
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    script_content TEXT NOT NULL,
                    schedule_time TIMESTAMP NOT NULL,
                    status TEXT DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')

    # Execution History Table
    c.execute('''CREATE TABLE IF NOT EXISTS executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id INTEGER,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    status TEXT,
                    output TEXT,
                    error_log TEXT,
                    FOREIGN KEY(task_id) REFERENCES tasks(id)
                )''')
    
    conn.commit()
    conn.close()

def add_task(title, script_content, schedule_time):
    """Adds a new task to the schedule."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO tasks (title, script_content, schedule_time) VALUES (?, ?, ?)",
              (title, script_content, schedule_time))
    conn.commit()
    task_id = c.lastrowid
    conn.close()
    return task_id

def get_pending_tasks():
    """Returns all tasks that are Pending and due for execution."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Select tasks that are Pending AND their schedule_time is less than or equal to proper now
    # Note: SQLite string comparison works for ISO8601 dates
    c.execute("SELECT * FROM tasks WHERE status = 'Pending' AND schedule_time <= ?", (now,))
    tasks = c.fetchall()
    conn.close()
    
    # Convert tuple rows to dicts
    return [
        {"id": row[0], "title": row[1], "script": row[2], "time": row[3], "status": row[4]}
        for row in tasks
    ]

def get_all_tasks():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM tasks ORDER BY schedule_time DESC")
    rows = c.fetchall()
    conn.close()
    return [
        {"id": row[0], "title": row[1], "script": row[2], "time": row[3], "status": row[4], "created": row[5]}
        for row in rows
    ]

def update_task_status(task_id, status):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()

def log_execution(task_id, status, output, error):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO executions (task_id, start_time, end_time, status, output, error_log) VALUES (?, ?, ?, ?, ?, ?)",
              (task_id, now, now, status, output, error))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Join with tasks to get titles
    c.execute('''SELECT e.id, t.title, e.start_time, e.status, e.output, e.error_log 
                 FROM executions e 
                 JOIN tasks t ON e.task_id = t.id 
                 ORDER BY e.start_time DESC''')
    rows = c.fetchall()
    conn.close()
    return [
        {"id": r[0], "title": r[1], "start": r[2], "status": r[3], "output": r[4], "error": r[5]}
        for r in rows
    ]
