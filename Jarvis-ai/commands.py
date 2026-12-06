import datetime
import os
import platform
import subprocess
import urllib.parse
import webbrowser


def handle_local_command(command: str) -> str | None:
    """
    Execute local OS or web actions.
    Returns a spoken confirmation string if handled, or None to pass to Gemini.
    """
    if "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    if "open google" in command:
        webbrowser.open("https://www.google.com")
        return "Opening Google."

    if "open github" in command:
        webbrowser.open("https://github.com")
        return "Opening GitHub."

    if command.startswith("search for ") or command.startswith("google "):
        query = command.replace("search for ", "", 1).replace("google ", "", 1).strip()
        if query:
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            webbrowser.open(url)
            return f"Searching Google for {query}."

    if "time" in command and ("what" in command or "current" in command):
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"It is currently {now}."

    if "date" in command and ("what" in command or "today" in command):
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {today}."

    if "open notepad" in command or "open calculator" in command:
        return _open_system_app(command)

    return None


def _open_system_app(command: str) -> str:
    """Open basic OS apps across Windows, macOS, and Linux."""
    system = platform.system()
    try:
        if "notepad" in command:
            if system == "Windows":
                os.startfile("notepad.exe")
            elif system == "Darwin":
                subprocess.Popen(["open", "-a", "TextEdit"])
            else:
                subprocess.Popen(["gedit"])
            return "Opening text editor."

        if "calculator" in command:
            if system == "Windows":
                os.startfile("calc.exe")
            elif system == "Darwin":
                subprocess.Popen(["open", "-a", "Calculator"])
            else:
                subprocess.Popen(["gnome-calculator"])
            return "Opening calculator."
    except Exception:
        return "I could not open that application on this system."

    return "Application not recognized."
