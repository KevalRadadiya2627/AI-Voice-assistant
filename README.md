PC Voice Assistant

Setup:
1. Open PowerShell in E:\internship\task-12
2. Create a virtual environment:
   py -m venv .venv
3. Activate it:
   .\.venv\Scripts\Activate.ps1
4. Install the packages:
   pip install -r requirements.txt
5. Start the assistant:
   python main.py

Try saying:
- Open YouTube
- Open Notepad
- Search for Python tutorials
- Stop listening

Speech recognition uses an internet connection and Google's web recognizer.
It does not require an API key. Text-to-speech runs locally.