import re


def parse_command(phrase):
    text = phrase.strip()

    if text.lower() in {"stop", "stop listening", "quit", "exit", "goodbye"}:
        return "stop", None

    match = re.fullmatch(
        r"open\s+(.+?)\s+and\s+search\s+(?:for\s+)?(.+)",
        text,
        re.IGNORECASE,
    )
    if match:
        platform = match.group(1).strip()
        query = match.group(2).strip()
        return "platform_search", (platform, query)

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
