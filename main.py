from assistant.commands import parse_command
from assistant.actions import perform_action

print("Type a command. Type 'stop listening' to exit.")

try:
    while True:
        phrase = input("You: ").strip()

        if not phrase:
            continue

        action, argument = parse_command(phrase)

        if action == "stop":
            print("Assistant: Goodbye.")
            break

        if action:
            print("Assistant:", perform_action(action, argument))
        else:
            print("Assistant: I do not know that command yet.")

except KeyboardInterrupt:
    print("\nAssistant: Stopped.")
