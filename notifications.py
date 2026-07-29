import pyttsx3

engine = pyttsx3.init()

def show_notification(title, message):
    notification.notify(
        title=title,
        message=message,
        app_name='Reminder App',
        timeout=10
    )

def speak(text):
    engine.say(text)
    engine.runAndWait()