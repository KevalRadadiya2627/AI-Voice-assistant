# JARVIS PC Voice Assistant

A Windows desktop assistant with a sci-fi HUD-style interface. It supports typed commands and one-shot voice commands.

## Setup

Use Python 3.13 because PyAudio is installed as a prebuilt wheel for this version.

    py -3.13 -m venv .venv313
    .\.venv313\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

## Run

    python main.py

Type commands in the bottom command bar, press Enter or RUN, or press MIC for one voice command. For hands-free use, switch VOICE MODE ON and say “Hey Jarvis” followed by a command. Switch it off when finished.

Examples:

- Open YouTube
- Open Notepad
- Open Brave and search Python tutorials
- Send WhatsApp message to Kevin "hi how are you"

WhatsApp messages are left as drafts. Check the selected contact and message, then press Send yourself. The desktop app and its contact names must be available in WhatsApp. The browser link is used if the desktop workflow cannot start.

Speech recognition uses an internet connection and Google's web recognizer. In hands-free mode, detected speech is sent for transcription until VOICE MODE is turned off. No API key is required. Text-to-speech runs locally.

