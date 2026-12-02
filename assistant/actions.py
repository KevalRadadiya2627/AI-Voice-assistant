import os
import shutil
import subprocess
import urllib.parse
import webbrowser
from pathlib import Path

from config import WEBSITES, WINDOWS_APPS


SEARCH_SITES = {
    "youtube": "https://www.youtube.com/results?search_query={query}",
    "google": "https://www.google.com/search?q={query}",
    "brave search": "https://search.brave.com/search?q={query}",
    "bing": "https://www.bing.com/search?q={query}",
    "duckduckgo": "https://duckduckgo.com/?q={query}",
}

BROWSERS = {
    "brave": (["Brave"], "https://search.brave.com/search?q={query}"),
    "chrome": (["Google Chrome", "Chrome"], "https://www.google.com/search?q={query}"),
    "edge": (["Microsoft Edge", "Edge"], "https://www.bing.com/search?q={query}"),
    "firefox": (["Firefox", "Mozilla Firefox"], "https://www.google.com/search?q={query}"),
    "opera": (["Opera"], "https://www.google.com/search?q={query}"),
    "opera gx": (["Opera GX"], "https://www.google.com/search?q={query}"),
    "vivaldi": (["Vivaldi"], "https://www.google.com/search?q={query}"),
}

PLATFORM_ALIASES = {
    "google chrome": "chrome",
    "chrome browser": "chrome",
    "chorme": "chrome",
    "microsoft edge": "edge",
    "edge browser": "edge",
    "brave browser": "brave",
    "mozilla firefox": "firefox",
    "firefox browser": "firefox",
}


def normalize_platform(platform):
    name = " ".join(platform.casefold().split())

    if name in PLATFORM_ALIASES:
        return PLATFORM_ALIASES[name]

    for alias in sorted(PLATFORM_ALIASES, key=len, reverse=True):
        if name.endswith(" " + alias):
            return PLATFORM_ALIASES[alias]

    return name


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
    if action == "whatsapp_message":
        contact, message = argument
        encoded_message = urllib.parse.quote(message, safe="")
        desktop_url = f"whatsapp://send?text={encoded_message}"

        try:
            os.startfile(desktop_url)
            return (
                f"Opened WhatsApp Desktop with your message ready. "
                f"Select {contact}, review the message, and press Send."
            )
        except OSError:
            browser_url = f"https://wa.me/?text={encoded_message}"
            webbrowser.open(browser_url)
            return (
                f"Opened WhatsApp in your browser with the message ready. "
                f"Select {contact}, review the message, and press Send."
            )

    if action == "platform_search":
        platform, search_text = argument
        platform_name = normalize_platform(platform)
        encoded_query = urllib.parse.quote_plus(search_text)

        if platform_name in BROWSERS:
            shortcut_names, url_template = BROWSERS[platform_name]
            shortcut = None

            for shortcut_name in shortcut_names:
                shortcut = find_start_menu_shortcut(shortcut_name)
                if shortcut:
                    break

            if not shortcut:
                return (
                    f"I could not find {platform}. "
                    "Check its exact name in the Windows Start Menu."
                )

            url = url_template.format(query=encoded_query)
            os.startfile(str(shortcut), arguments=url)
            return f"Searching for {search_text} in {platform}."

        if platform_name == "spotify":
            spotify_uri = f"spotify:search:{encoded_query}"
            try:
                os.startfile(spotify_uri)
                return f"Searching Spotify for {search_text}."
            except OSError:
                url = f"https://open.spotify.com/search/{encoded_query}"
                webbrowser.open(url)
                return f"Opening Spotify search for {search_text} in your browser."

        if platform_name in SEARCH_SITES:
            url = SEARCH_SITES[platform_name].format(query=encoded_query)
            webbrowser.open(url)
            return f"Searching {platform} for {search_text}."

        return (
            f"Search is not configured for {platform}. "
            "You can still open an installed app with 'open <app name>'."
        )

    if action == "open":
        target = argument.strip().strip('"')
        target_lower = target.casefold()

        if target_lower in WEBSITES:
            webbrowser.open(WEBSITES[target_lower])
            return f"Opening {target}."

        if target_lower in WINDOWS_APPS:
            subprocess.Popen(WINDOWS_APPS[target_lower])
            return f"Opening {target}."

        path = Path(target).expanduser()

        if path.exists():
            os.startfile(str(path.resolve()))
            return f"Opening {target}."

        shortcut = find_start_menu_shortcut(target)

        if shortcut:
            os.startfile(str(shortcut))
            return f"Opening {target}."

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


