import subprocess
import urllib.parse
import webbrowser

from config import WEBSITES, WINDOWS_APPS


def perform_action(action, argument):
    if action == "open":
        if argument in WEBSITES:
            webbrowser.open(WEBSITES[argument])
            return f"Opening {argument}."

        if argument in WINDOWS_APPS:
            subprocess.Popen(WINDOWS_APPS[argument])
            return f"Opening {argument}."

    if action == "search":
        query = urllib.parse.quote_plus(argument)
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching for {argument}."

    return "That action is not supported."