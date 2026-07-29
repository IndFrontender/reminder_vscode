from plyer import notification
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import time
from datetime import datetime, timedelta
import speech_recognition as sr
from database import Database
from notifications import show_notification, speak

class ReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Напоминалка")
        self.db = Database()
        self.db.init_db()
        self.db.update_overdue()

        # Фильтр статуса
        self.status_var = tk.StringVar(value='Все')
        ttk.Label(root, text="Фильтр по статусу:").grid(row=0, column=0, padx=5, pady=5)
        self.status_combo = ttk.Combobox(root, textvariable=self.status_var, values=['Все', 'Ожидает', 'Готово', 'Просрочено', 'Отменено'])
        self.status_combo.grid(row=0, column=1, padx=5, pady=5)
        self.status_combo.bind('<<ComboboxSelected>>', self.refresh_list)

        # Кнопка добавить
        ttk.Button(root, text="Добавить напоминание", command=self.add_reminder).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(root, text="Добавить голосом", command=self.add_reminder_voice).grid(row=0, column=3, padx=5, pady=5)

        # Treeview для списка
        self.tree = ttk.Treeview(root, columns=('id', 'title', 'description', 'datetime', 'status'), show='headings')
        self.tree.heading('id', text='ID')
        self.tree.heading('title', text='Заголовок')
        self.tree.heading('description', text='Описание')
        self.tree.heading('datetime', text='Дата и время')
        self.tree.heading('status', text='Статус')
        self.tree.column('id', width=50)
        self.tree.column('title', width=150)
        self.tree.column('description', width=200)
        self.tree.column('datetime', width=150)
        self.tree.column('status', width=100)
        self.tree.grid(row=1, column=0, columnspan=3, padx=5, pady=5)

        # Кнопки действий
        ttk.Button(root, text="Удалить", command=self.delete_reminder).grid(row=2, column=0, padx=5, pady=5)
        ttk.Button(root, text="Отметить Готово", command=lambda: self.update_status('Готово')).grid(row=2, column=1, padx=5, pady=5)
        ttk.Button(root, text="Отменить", command=lambda: self.update_status('Отменено')).grid(row=2, column=2, padx=5, pady=5)

        # Кнопка напомнить через 10 минут
        ttk.Button(root, text="Напомнить через 10 минут", command=self.remind_in_10_min).grid(row=3, column=0, columnspan=3, padx=5, pady=5)

        self.refresh_list()

        # Поток для проверки напоминаний
        self.check_thread = threading.Thread(target=self.check_reminders, daemon=True)
        self.check_thread.start()

    def refresh_list(self, event=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        status = self.status_var.get()
        if status == 'Все':
            reminders = self.db.get_reminders()
        else:
            reminders = self.db.get_reminders(status_filter=status)
        for r in reminders:
            self.tree.insert('', 'end', values=(r['id'], r['title'], r['description'], r['datetime'], r['status']))
        self.root.update()

    def add_reminder(self):
        title = simpledialog.askstring("Заголовок", "Введите заголовок:")
        if not title:
            return
        desc = simpledialog.askstring("Описание", "Введите описание:")
        date_str = simpledialog.askstring("Дата", "Введите дату (YYYY-MM-DD):")
        time_str = simpledialog.askstring("Время", "Введите время (HH:MM):")
        try:
            dt = datetime.fromisoformat(f"{date_str}T{time_str}")
            self.db.add_reminder(title, desc, dt.isoformat())
            self.refresh_list()
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты или времени")

    def add_reminder_voice(self):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            messagebox.showinfo("Голосовой ввод", "Скажите напоминание, например: 'Напомни через 10 минут купить молоко'")
            try:
                audio = recognizer.listen(source, timeout=5)
                text = recognizer.recognize_google(audio, language='ru-RU')
                # Простой парсинг: ищем "через X минут"
                import re
                match = re.search(r'через (\d+) минут', text, re.IGNORECASE)
                if match:
                    minutes = int(match.group(1))
                    title = text.replace(match.group(0), '').strip()
                    dt = (datetime.now() + timedelta(minutes=minutes)).isoformat()
                else:
                    # По умолчанию через 10 минут
                    title = text
                    dt = (datetime.now() + timedelta(minutes=10)).isoformat()
                self.db.add_reminder(title, '', dt)
                self.refresh_list()
                speak(f"Напоминание добавлено: {title}")
            except sr.UnknownValueError:
                messagebox.showerror("Ошибка", "Не удалось распознать речь")
            except sr.RequestError:
                messagebox.showerror("Ошибка", "Ошибка сервиса распознавания")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def delete_reminder(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите напоминание")
            return
        item = self.tree.item(selected[0])
        reminder_id = item['values'][0]
        self.db.delete_reminder(reminder_id)
        self.refresh_list()

    def update_status(self, status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите напоминание")
            return
        item = self.tree.item(selected[0])
        reminder_id = item['values'][0]
        self.db.update_status(reminder_id, status)
        self.refresh_list()

    def remind_in_10_min(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите напоминание для повторения")
            return
        item = self.tree.item(selected[0])
        title = item['values'][1]
        desc = item['values'][2]
        new_dt = (datetime.now() + timedelta(minutes=10)).isoformat()
        self.db.add_reminder(title, desc, new_dt)
        self.refresh_list()
        messagebox.showinfo("Успех", "Напоминание добавлено на 10 минут позже")

    def check_reminders(self):
        while True:
            self.db.update_overdue()
            due = self.db.get_due_reminders()
            for r in due:
                show_notification(r['title'], r['description'] or '')
                speak(f"Напоминание: {r['title']}")
                self.db.mark_shown(r['id'])
            self.root.after(0, self.refresh_list)
            time.sleep(60)  # Проверять каждую минуту
            self.db.update_overdue()
            time.sleep(60)  # Проверка каждые 60 секунд

if __name__ == "__main__":
    root = tk.Tk()
    app = ReminderApp(root)
    root.mainloop()