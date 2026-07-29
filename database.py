import sqlite3
import datetime

class Database:
    def __init__(self, db_path='reminders.db'):
        self.db_path = db_path

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL,
                        description TEXT,
                        datetime TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'Ожидает',
                        shown INTEGER DEFAULT 0
                    )''')
        conn.commit()
        conn.close()

    def add_reminder(self, title, description, dt, status='Ожидает'):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('INSERT INTO reminders (title, description, datetime, status) VALUES (?, ?, ?, ?)',
                  (title, description, dt, status))
        conn.commit()
        conn.close()

    def delete_reminder(self, reminder_id):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
        conn.commit()
        conn.close()

    def update_status(self, reminder_id, status):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE reminders SET status = ? WHERE id = ?', (status, reminder_id))
        conn.commit()
        conn.close()

    def get_reminders(self, status_filter=None):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        if status_filter:
            c.execute('SELECT id, title, description, datetime, status, shown FROM reminders WHERE status = ? ORDER BY datetime', (status_filter,))
        else:
            c.execute('SELECT id, title, description, datetime, status, shown FROM reminders ORDER BY datetime')
        rows = c.fetchall()
        conn.close()
        return [{'id': r[0], 'title': r[1], 'description': r[2], 'datetime': r[3], 'status': r[4], 'shown': r[5]} for r in rows]

    def update_overdue(self):
        now = datetime.datetime.now().isoformat()
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE reminders SET status = ? WHERE datetime < ? AND status = ?', ('Просрочено', now, 'Ожидает'))
        conn.commit()
        conn.close()

    def get_due_reminders(self):
        now = datetime.datetime.now().isoformat()
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT id, title, description, datetime FROM reminders WHERE status = ? AND datetime <= ? AND shown = 0', ('Ожидает', now))
        rows = c.fetchall()
        conn.close()
        return [{'id': r[0], 'title': r[1], 'description': r[2], 'datetime': r[3]} for r in rows]