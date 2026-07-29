# README.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: reminder_vscode (Напоминалка)

Tkinter desktop app for reminders with two input modes: manual form (title + description + date + time) and voice ("напомни через 10 минут купить молоко"). Uses `plyer` for OS-native notifications, `pyttsx3` for TTS, `speech_recognition` for STT (Google).

## Common commands

```bash
pip install -r requirements.txt     # plyer, speechrecognition, pyttsx3
python main.py
```

The reminder DB (`reminders.db`) and a sample `.wmv` demo video sit at the repo root.

## Architecture

```
main.py             ← ReminderApp (Tkinter root), threading.Timer for check_reminders
database.py         ← Database: init_db, add/get/update/delete, get_due_reminders, update_overdue, mark_shown
notifications.py    ← show_notification (plyer), speak (pyttsx3)
reminders.db        ← SQLite: id, title, description, datetime, status
```

`main.py` runs a background thread that polls the DB every ~60s and fires OS notifications + TTS for due items. The `add_reminder_voice()` parser uses a regex to extract "через N минут" — anything else defaults to 10 minutes from now.

## Conventions

- Date input: `YYYY-MM-DD`; time input: `HH:MM`. Validation happens at the form layer, not the DB.
- Status values are free-form Russian strings: `Ожидает` / `Готово` / `Просрочено` / `Отменено`. Don't add new ones without a migration.
- Voice STT is `language='ru-RU'` — the parser assumes Russian phrasing.
