def parse_command(phrase):
    text = phrase.strip()

    if text.lower() in {"stop", "stop listening", "quit", "exit", "goodbye"}:
        return "stop", None

    for prefix in ("open ", "launch ", "start "):
        if text.lower().startswith(prefix):
            target = text[len(prefix):].strip().strip('"')
            if target:
                return "open", target
            return None, None

    if text.lower().startswith("search for "):
        query = text[len("search for "):].strip()
        if query:
            return "search", query

    return None, None