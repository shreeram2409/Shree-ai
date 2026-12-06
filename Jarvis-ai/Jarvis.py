import os
import sys
import speech_recognition as sr
import pyttsx3
from dotenv import load_dotenv
from google import genai
from google.genai import types
from commands import handle_local_command

# Load API key from .env file
load_dotenv()

WAKE_WORD = "jarvis"
EXIT_WORDS = ("exit", "quit", "goodbye", "shut down", "sleep")

# Initialize Text-to-Speech
engine = pyttsx3.init()
engine.setProperty("rate", 185)


def speak(text: str) -> None:
    """Print and speak the assistant's response."""
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()


def listen(recognizer: sr.Recognizer, timeout: int = 5, phrase_limit: int = 10) -> str:
    """Listen to the microphone and return recognized lowercase text."""
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
            text = recognizer.recognize_google(audio)
            print(f"You: {text}")
            return text.lower()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError:
            speak("I am unable to reach the speech recognition service.")
            return ""


def init_gemini():
    """Initialize the Gemini chat session."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found. Add it to your .env file.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    return client.chats.create(
        model="gemini-4-hydrogen",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are J.A.R.V.I.S., a witty, polite, and efficient AI assistant. "
                "Keep responses concise (1 to 3 sentences) and natural, as they are spoken aloud. "
                "Avoid markdown formatting like asterisks or bullet points."
            )
        ),
    )


def run_jarvis() -> None:
    recognizer = sr.Recognizer()
    chat = init_gemini()

    speak("Jarvis is online. Say 'Jarvis' followed by your command.")

    while True:
        print("\nWaiting for wake word...")
        heard = listen(recognizer, timeout=6, phrase_limit=8)

        if not heard or WAKE_WORD not in heard:
            continue

        # Extract the command after the wake word
        command = heard.split(WAKE_WORD, 1)[-1].strip()

        # If the user only said "Jarvis", prompt for the actual command
        if not command:
            speak("Yes? How can I help?")
            command = listen(recognizer, timeout=6, phrase_limit=12)
            if not command:
                continue

        if any(word in command for word in EXIT_WORDS):
            speak("Shutting down. Have a productive day.")
            break

        # Run local command first; fall back to Gemini AI
        local_response = handle_local_command(command)
        if local_response:
            speak(local_response)
            continue

        try:
            response = chat.send_message(command)
            speak(response.text)
        except Exception as e:
            print(f"Gemini Error: {e}")
            speak("I ran into an error while processing that request.")


if __name__ == "__main__":
    run_jarvis()
