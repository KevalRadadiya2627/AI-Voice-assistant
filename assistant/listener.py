import speech_recognition as sr


def listen():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.4)
            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8,
            )

        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text.lower().strip()

    except sr.WaitTimeoutError:
        return ""

    except sr.UnknownValueError:
        print("I could not understand that.")
        return ""

    except sr.RequestError as error:
        print(f"Speech service error: {error}")
        return ""

    except (OSError, AttributeError) as error:
        print(f"Microphone error: {error}")
        return ""