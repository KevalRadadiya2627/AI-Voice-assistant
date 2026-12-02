def parse_command(phrase):
    text = phrase.lower().strip()

    if text in {"stop", "stop listening", "quit", "exit", "goodbye"}:
        return "stop", None

    for prefix in ("open ", "launch ", "start "):
        if text.startswith(prefix):
            target = text[len(prefix):].strip()

            allowed_targets = {
                "youtube",
                "google",
                "notepad",
                "calculator",
            }

            if target in allowed_targets:
                return "open", target

            return None, None

    if text.startswith("search for "):
        query = text[len("search for "):].strip()

        if query:
            return "search", query

    return None, None