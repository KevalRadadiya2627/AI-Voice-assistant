from assistant.listener import listen
from assistant.speaker import speak
from assistant.commands import parse_command
from assistant.actions import perform_action


def main():
    speak("Assistant is ready. Say a command, or say stop listening.")

    while True:
        phrase = listen()

        if not phrase:
            continue

        action, argument = parse_command(phrase)

        if action == "stop":
            speak("Goodbye.")
            break

        if action:
            response = perform_action(action, argument)
            speak(response)
        else:
            speak("I do not know that command yet.")


if __name__ == "__main__":
    main()