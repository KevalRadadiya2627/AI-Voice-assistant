import re
import time

import speech_recognition as sr


def _recognize(audio, recognizer):
    return recognizer.recognize_google(audio, language="en-IN").strip()


def listen():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)

        text = _recognize(audio, recognizer)
        print(f"You said: {text}")
        return text

    except sr.WaitTimeoutError as error:
        raise RuntimeError(
            "No speech detected. Click MIC, wait for Listening, then speak."
        ) from error
    except sr.UnknownValueError as error:
        raise RuntimeError(
            "Speech was heard but not understood. Try speaking closer to the mic."
        ) from error
    except sr.RequestError as error:
        raise RuntimeError(
            f"Speech recognition service/network error: {error}"
        ) from error
    except (OSError, AttributeError) as error:
        raise RuntimeError(
            f"Microphone error: {error}. Check the selected Windows input device."
        ) from error


def listen_continuously(stop_event, on_command, on_status):
    """Listen while voice mode is enabled; only accept commands after Jarvis."""
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 0.9
    wake_pattern = re.compile(r"^(?:hey\s+)?jarvis[\s,.:!?-]*(.*)$", re.IGNORECASE)
    armed_until = 0

    try:
        with sr.Microphone() as source:
            on_status("Calibrating microphone...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            on_status("Hands-free mode on. Say Hey Jarvis, then a command.")

            while not stop_event.is_set():
                try:
                    audio = recognizer.listen(
                        source,
                        timeout=0.8,
                        phrase_time_limit=7,
                    )
                except sr.WaitTimeoutError:
                    continue

                try:
                    phrase = _recognize(audio, recognizer)
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as error:
                    raise RuntimeError(
                        f"Speech service/network error: {error}"
                    ) from error

                if stop_event.is_set():
                    break

                if not phrase:
                    continue

                wake_match = wake_pattern.match(phrase.strip())
                if wake_match:
                    command = wake_match.group(1).strip()
                    if command:
                        on_command(command)
                        armed_until = 0
                    else:
                        armed_until = time.monotonic() + 8
                        on_status("Jarvis heard you. Say the command now.")
                    continue

                if time.monotonic() <= armed_until:
                    on_command(phrase)
                    armed_until = 0

    except (OSError, AttributeError) as error:
        raise RuntimeError(
            f"Microphone error: {error}. Check the selected Windows input device."
        ) from error

