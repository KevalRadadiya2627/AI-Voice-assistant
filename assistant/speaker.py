import pyttsx3


_engine = pyttsx3.init()
_engine.setProperty("rate", 175)


def speak(message):
    print(f"Assistant: {message}")
    _engine.say(message)
    _engine.runAndWait()