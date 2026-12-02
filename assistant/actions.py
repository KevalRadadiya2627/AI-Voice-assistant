import os
import shutil
import subprocess
import urllib.parse
import webbrowser
from pathlib import Path

from config import WEBSITES, WINDOWS_APPS


def find_start_menu_shortcut(target):
    """Find an app shortcut by its exact Start Menu name."""
    folders = [
        Path(os.environ.get("APPDATA", ""))
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs",
        Path(os.environ.get("PROGRAMDATA", ""))
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs",
    ]

    wanted = target.casefold()

    for folder in folders:
        if not folder.is_dir():
            continue

        for current_folder, _, filenames in os.walk(folder):
            for filename in filenames:
                shortcut = Path(current_folder) / filename

                if shortcut.stem.casefold() == wanted:
                    if shortcut.suffix.lower() in {".lnk", ".url"}:
                        return shortcut

    return None


def perform_action(action, argument):
    if action == "youtube_search":
        query = urllib.parse.quote_plus(argument)
        url = f"https://www.youtube.com/results?search_query={query}"
        webbrowser.open(url)
        return f"Searching YouTube for {argument}."

    if action == "open":
        target = argument.strip().strip('"')
        target_lower = target.casefold()

        if target_lower in WEBSITES:
            webbrowser.open(WEBSITES[target_lower])
            return f"Opening {target}."

        if target_lower in WINDOWS_APPS:
            subprocess.Popen(WINDOWS_APPS[target_lower])
            return f"Opening {target}."

        # Open a file or folder when you provide its path.
        path = Path(target).expanduser()

        if path.exists():
            os.startfile(str(path.resolve()))
            return f"Opening {target}."

        # Look for an installed app's Start Menu shortcut.
        shortcut = find_start_menu_shortcut(target)

        if shortcut:
            os.startfile(str(shortcut))
            return f"Opening {target}."

        # Also allow executable programs available on PATH.
        executable = shutil.which(target)

        if executable:
            os.startfile(executable)
            return f"Opening {target}."

        return (
            f"I could not find {target}. "
            "Try the app's exact Start Menu name or provide a file path."
        )

    if action == "search":
        query = urllib.parse.quote_plus(argument)
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching for {argument}."

    return "That action is not supported."
