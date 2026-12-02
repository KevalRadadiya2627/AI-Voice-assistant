import math
import queue
import threading
import tkinter as tk
from datetime import datetime

from assistant.actions import perform_action
from assistant.commands import parse_command


BG = "#050a11"
PANEL = "#0a1420"
PANEL_ALT = "#0d1b29"
BORDER = "#15394b"
CYAN = "#27d9ff"
CYAN_DIM = "#1284a1"
BLUE = "#3e78ff"
TEXT = "#d7f7ff"
MUTED = "#6f9aaa"
GREEN = "#37f5b2"
RED = "#ff5b6e"
FONT = "Segoe UI"
MONO = "Consolas"


class JarvisDashboard:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("JARVIS | Personal AI Assistant")
        self.root.geometry("1440x900")
        self.root.minsize(1080, 720)
        self.root.configure(bg=BG)

        self.events = queue.Queue()
        self.busy = False
        self.listening = False
        self.voice_mode = False
        self.voice_stop_event = None
        self.phase = 0

        self._build_layout()
        self._refresh_clock()
        self._animate_radar()
        self.root.after(120, self._poll_events)

    def _build_layout(self):
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        header = tk.Frame(self.root, bg=BG, height=78)
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(14, 10))
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        tk.Label(
            header, text="◈  J A R V I S", bg=BG, fg=CYAN,
            font=(MONO, 19, "bold")
        ).grid(row=0, column=0, sticky="w")

        self.clock_label = tk.Label(
            header, text="--:--:--", bg=BG, fg=TEXT,
            font=(MONO, 20, "bold")
        )
        self.clock_label.grid(row=0, column=1)

        status_box = tk.Frame(header, bg=BG)
        status_box.grid(row=0, column=2, sticky="e")
        self.top_status = tk.Label(
            status_box, text="● SYSTEM ONLINE", bg=BG, fg=GREEN,
            font=(MONO, 10, "bold")
        )
        self.top_status.pack(anchor="e")
        tk.Label(
            status_box, text="LOCAL DESKTOP ASSISTANT", bg=BG, fg=MUTED,
            font=(MONO, 8)
        ).pack(anchor="e", pady=(5, 0))

        body = tk.Frame(self.root, bg=BG)
        body.grid(row=1, column=0, sticky="nsew", padx=24)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, minsize=245, weight=0)
        body.grid_columnconfigure(1, weight=1)
        body.grid_columnconfigure(2, minsize=300, weight=0)

        self._build_left_panel(body)
        self._build_core_panel(body)
        self._build_right_panel(body)
        self._build_command_bar()

    def _panel(self, parent, title, subtitle=None):
        frame = tk.Frame(
            parent, bg=PANEL, highlightbackground=BORDER,
            highlightthickness=1
        )
        heading = tk.Frame(frame, bg=PANEL)
        heading.pack(fill="x", padx=15, pady=(14, 8))
        tk.Label(
            heading, text=title.upper(), bg=PANEL, fg=CYAN,
            font=(MONO, 10, "bold")
        ).pack(anchor="w")
        if subtitle:
            tk.Label(
                heading, text=subtitle.upper(), bg=PANEL, fg=MUTED,
                font=(MONO, 8)
            ).pack(anchor="w", pady=(4, 0))
        return frame

    def _build_left_panel(self, parent):
        left = tk.Frame(parent, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.grid_columnconfigure(0, weight=1)

        status = self._panel(left, "System status", "Assistant services")
        status.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        for label, value, color in [
            ("COMMAND ENGINE", "READY", GREEN),
            ("MICROPHONE", "ON DEMAND", CYAN),
            ("VOICE REPLY", "AVAILABLE", CYAN),
        ]:
            row = tk.Frame(status, bg=PANEL)
            row.pack(fill="x", padx=15, pady=7)
            tk.Label(
                row, text=label, bg=PANEL, fg=MUTED, font=(MONO, 8)
            ).pack(side="left")
            tk.Label(
                row, text=value, bg=PANEL, fg=color, font=(MONO, 8, "bold")
            ).pack(side="right")

        quick = self._panel(left, "Quick launch", "Tap to run a command")
        quick.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        for command in ("Open YouTube", "Open Notepad", "Open WhatsApp"):
            button = tk.Button(
                quick, text="›  " + command, anchor="w",
                command=lambda value=command: self._submit(value),
                bg=PANEL_ALT, fg=TEXT, activebackground="#123348",
                activeforeground=CYAN, relief="flat", bd=0,
                font=(FONT, 9), padx=10, pady=9, cursor="hand2"
            )
            button.pack(fill="x", padx=12, pady=4)

        tips = self._panel(left, "Voice input", "Speech recognition")
        tips.grid(row=2, column=0, sticky="ew")
        tk.Label(
            tips,
            text="MIC: one command per click.\n"
                 "VOICE MODE: say Hey Jarvis.\n\n"
                 "Try:\nHey Jarvis, open YouTube\n"
                 "Hey Jarvis, search Python\n\n"
                 "Voice mode uses online recognition.\nTurn it off when done.",
            justify="left", bg=PANEL, fg=MUTED,
            font=(FONT, 9), padx=15, pady=7
        ).pack(anchor="w")

    def _build_core_panel(self, parent):
        center = tk.Frame(parent, bg=BG)
        center.grid(row=0, column=1, sticky="nsew", padx=10)
        center.grid_rowconfigure(1, weight=1)
        center.grid_columnconfigure(0, weight=1)

        headline = tk.Frame(center, bg=BG)
        headline.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        tk.Label(
            headline, text="PERSONAL AI  /  DESKTOP CONTROL",
            bg=BG, fg=MUTED, font=(MONO, 9)
        ).pack()
        tk.Label(
            headline, text="READY TO ASSIST",
            bg=BG, fg=TEXT, font=(MONO, 18, "bold")
        ).pack(pady=(5, 2))
        self.center_status = tk.Label(
            headline, text="Awaiting command", bg=BG, fg=CYAN_DIM,
            font=(FONT, 9)
        )
        self.center_status.pack()

        radar_frame = tk.Frame(
            center, bg=PANEL, highlightbackground=BORDER,
            highlightthickness=1
        )
        radar_frame.grid(row=1, column=0, sticky="nsew")
        radar_frame.grid_rowconfigure(0, weight=1)
        radar_frame.grid_columnconfigure(0, weight=1)

        self.radar = tk.Canvas(
            radar_frame, bg="#07111c", highlightthickness=0,
            height=440
        )
        self.radar.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        footer = tk.Frame(center, bg=BG)
        footer.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        for text in ("VOICE CONTROL", "APP LAUNCH", "WEB SEARCH", "WHATSAPP DRAFT"):
            tk.Label(
                footer, text="◇  " + text, bg=BG, fg=CYAN_DIM,
                font=(MONO, 8)
            ).pack(side="left", expand=True)

    def _build_right_panel(self, parent):
        right = tk.Frame(parent, bg=BG)
        right.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        info = self._panel(right, "Mission console", "Available actions")
        info.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tk.Label(
            info,
            text="OPEN APPS & FILES\nSEARCH WEB / YOUTUBE\n"
                 "DRAFT WHATSAPP MESSAGE\n\n"
                 "WhatsApp drafts stay unsent.\nReview the contact before\n"
                 "pressing Send.",
            justify="left", bg=PANEL, fg=TEXT,
            font=(FONT, 9), padx=15, pady=8
        ).pack(anchor="w")

        activity = self._panel(right, "Activity log", "Latest commands")
        activity.grid(row=1, column=0, sticky="nsew")
        self.log = tk.Text(
            activity, bg=PANEL, fg=TEXT, insertbackground=CYAN,
            relief="flat", wrap="word", font=(MONO, 9),
            padx=12, pady=8, state="disabled"
        )
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.log.tag_configure("user", foreground=CYAN)
        self.log.tag_configure("assistant", foreground=GREEN)
        self.log.tag_configure("time", foreground=MUTED)

        self._add_log("JARVIS", "System initialized.")

    def _build_command_bar(self):
        bar = tk.Frame(
            self.root, bg=PANEL_ALT, highlightbackground=BORDER,
            highlightthickness=1
        )
        bar.grid(row=2, column=0, sticky="ew", padx=24, pady=16)
        bar.grid_columnconfigure(1, weight=1)

        tk.Label(
            bar, text="⌁", bg=PANEL_ALT, fg=CYAN,
            font=(FONT, 22, "bold")
        ).grid(row=0, column=0, padx=(16, 10), pady=12)

        self.command_entry = tk.Entry(
            bar, bg=PANEL_ALT, fg=TEXT, insertbackground=CYAN,
            relief="flat", font=(FONT, 12)
        )
        self.command_entry.grid(row=0, column=1, sticky="ew", pady=15)
        self.command_entry.insert(0, "Type a command, e.g. Open YouTube")
        self.command_entry.configure(fg=MUTED)
        self.command_entry.bind("<FocusIn>", self._clear_placeholder)
        self.command_entry.bind("<Return>", lambda event: self._submit_entry())

        self.mic_button = tk.Button(
            bar, text="🎙  MIC", command=self._listen_once,
            bg="#102b3b", fg=CYAN, activebackground="#16435a",
            activeforeground=TEXT, relief="flat", bd=0,
            font=(MONO, 10, "bold"), padx=16, pady=12, cursor="hand2"
        )
        self.mic_button.grid(row=0, column=2, padx=(8, 6), pady=8)

        self.voice_mode_button = tk.Button(
            bar, text="VOICE MODE OFF", command=self._toggle_voice_mode,
            bg="#102b3b", fg=GREEN, activebackground="#16435a",
            activeforeground=TEXT, relief="flat", bd=0,
            font=(MONO, 9, "bold"), padx=12, pady=12, cursor="hand2"
        )
        self.voice_mode_button.grid(row=0, column=3, padx=6, pady=8)

        self.run_button = tk.Button(
            bar, text="RUN  ➤", command=self._submit_entry,
            bg="#087f9e", fg="white", activebackground="#0c9fbe",
            activeforeground="white", relief="flat", bd=0,
            font=(MONO, 10, "bold"), padx=18, pady=12, cursor="hand2"
        )
        self.run_button.grid(row=0, column=4, padx=(0, 10), pady=8)

    def _clear_placeholder(self, _event=None):
        if self.command_entry.get() == "Type a command, e.g. Open YouTube":
            self.command_entry.delete(0, "end")
            self.command_entry.configure(fg=TEXT)

    def _submit_entry(self):
        text = self.command_entry.get().strip()
        if text == "Type a command, e.g. Open YouTube":
            return
        self.command_entry.delete(0, "end")
        self.command_entry.configure(fg=TEXT)
        self._submit(text)

    def _submit(self, phrase):
        if not phrase:
            return

        self._add_log("YOU", phrase)
        action, argument = parse_command(phrase)

        if action == "stop":
            if self.voice_stop_event:
                self.voice_mode = False
                self.voice_stop_event.set()
                self.voice_mode_button.configure(text="VOICE MODE OFF", fg=GREEN)
            self._set_status("Assistant stopped", False)
            self._add_log("JARVIS", "Assistant stopped.")
            return

        if not action:
            message = "I do not know that command yet."
            self._add_log("JARVIS", message)
            self.center_status.configure(text=message, fg=RED)
            return

        if self.busy:
            self._add_log("JARVIS", "Please wait for the current action.")
            return

        self.busy = True
        self._set_status("Executing command...", True)
        threading.Thread(
            target=self._run_action, args=(action, argument), daemon=True
        ).start()

    def _run_action(self, action, argument):
        try:
            result = perform_action(action, argument)
        except Exception as error:
            result = f"Action error: {error}"
        self.events.put(("reply", result))

    def _listen_once(self):
        if self.busy or self.listening or self.voice_mode:
            return

        self.listening = True
        self.mic_button.configure(text="LISTENING...", state="disabled")
        self._set_status("Listening for one command...", True)
        threading.Thread(target=self._capture_voice, daemon=True).start()

    def _toggle_voice_mode(self):
        if self.voice_mode:
            self.voice_mode = False
            if self.voice_stop_event:
                self.voice_stop_event.set()
            self.voice_mode_button.configure(text="VOICE MODE OFF", fg=GREEN)
            self._set_status("Hands-free mode stopped", False)
            return

        if self.busy or self.listening:
            self._set_status("Wait for the current voice action to finish.", False)
            return

        self.voice_mode = True
        self.voice_stop_event = threading.Event()
        self.voice_mode_button.configure(text="STOP VOICE MODE", fg=RED)
        self._set_status("Starting hands-free mode...", True)
        threading.Thread(
            target=self._continuous_voice,
            args=(self.voice_stop_event,),
            daemon=True
        ).start()

    def _continuous_voice(self, stop_event):
        try:
            from assistant.listener import listen_continuously

            listen_continuously(
                stop_event,
                lambda phrase: self.events.put(("handsfree_phrase", phrase)),
                lambda status: self.events.put(("voice_status", status)),
            )
        except Exception as error:
            self.events.put(("voice_error", str(error)))
        finally:
            self.events.put(("voice_stopped", None))

    def _capture_voice(self):
        try:
            from assistant.listener import listen
            phrase = listen()
        except Exception as error:
            self.events.put(("voice_error", str(error)))
            return
        self.events.put(("voice", phrase))

    def _poll_events(self):
        try:
            while True:
                kind, value = self.events.get_nowait()

                if kind == "voice_status":
                    if self.voice_mode:
                        self._set_status(value, True)

                elif kind == "handsfree_phrase":
                    self._submit(f"Hey Jarvis, {value}")

                elif kind == "voice_stopped":
                    if self.voice_mode:
                        self.voice_mode = False
                        self.voice_mode_button.configure(text="VOICE MODE OFF", fg=GREEN)
                        if not self.busy:
                            self._set_status("Hands-free mode stopped", False)

                elif kind == "voice":
                    self.listening = False
                    self.mic_button.configure(text="🎙  MIC", state="normal")
                    if value:
                        self._submit(value)
                    else:
                        self._set_status("No speech detected. Try again.", False)

                elif kind == "voice_error":
                    self.listening = False
                    self.voice_mode = False
                    if self.voice_stop_event:
                        self.voice_stop_event.set()
                    self.mic_button.configure(text="🎙  MIC", state="normal")
                    self.voice_mode_button.configure(text="VOICE MODE OFF", fg=GREEN)
                    self._add_log("JARVIS", value)
                    self._set_status(value, False)

                elif kind == "reply":
                    self.busy = False
                    self._add_log("JARVIS", value)
                    if self.voice_mode:
                        self._set_status("Voice mode active. Say Hey Jarvis.", True)
                    else:
                        self._set_status("Awaiting command", False)
                    try:
                        from assistant.speaker import speak
                        speak(value)
                    except Exception:
                        pass
        except queue.Empty:
            pass

        self.root.after(120, self._poll_events)

    def _add_log(self, speaker, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log.configure(state="normal")
        tag = "user" if speaker == "YOU" else "assistant"
        self.log.insert("end", f"{timestamp}  ", "time")
        self.log.insert("end", f"{speaker}\n", tag)
        self.log.insert("end", f"{message}\n\n")
        self.log.configure(state="disabled")
        self.log.see("end")

    def _set_status(self, message, active):
        color = CYAN if active else CYAN_DIM
        self.center_status.configure(text=message, fg=color)
        if self.voice_mode:
            top_text, top_color = "● HANDS-FREE ON", GREEN
        elif active:
            top_text, top_color = "● PROCESSING", CYAN
        else:
            top_text, top_color = "● SYSTEM ONLINE", GREEN

        self.top_status.configure(text=top_text, fg=top_color)

    def _refresh_clock(self):
        self.clock_label.configure(
            text=datetime.now().strftime("%I:%M:%S %p")
        )
        self.root.after(1000, self._refresh_clock)

    def _draw_radar(self):
        canvas = self.radar
        canvas.delete("all")
        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 280)
        cx, cy = width / 2, height / 2
        radius = min(width, height) * 0.38

        canvas.create_text(
            cx, 26, text="NEURAL COMMAND INTERFACE",
            fill=MUTED, font=(MONO, 9, "bold")
        )

        for factor, color in [
            (1.00, "#11435a"), (0.78, "#12617a"),
            (0.56, "#147b98"), (0.34, "#168eb0"),
            (0.13, CYAN)
        ]:
            r = radius * factor
            canvas.create_oval(
                cx-r, cy-r, cx+r, cy+r,
                outline=color, width=1
            )

        canvas.create_line(cx-radius, cy, cx+radius, cy, fill="#12394a")
        canvas.create_line(cx, cy-radius, cx, cy+radius, fill="#12394a")

        for angle in range(0, 360, 12):
            radians = math.radians(angle + self.phase)
            inner = radius * (0.88 if angle % 36 else 0.80)
            outer = radius * 0.97
            canvas.create_line(
                cx + math.cos(radians)*inner,
                cy + math.sin(radians)*inner,
                cx + math.cos(radians)*outer,
                cy + math.sin(radians)*outer,
                fill=CYAN_DIM if angle % 36 else CYAN,
                width=2 if angle % 36 == 0 else 1
            )

        sweep = math.radians(self.phase * 2)
        canvas.create_arc(
            cx-radius*0.91, cy-radius*0.91,
            cx+radius*0.91, cy+radius*0.91,
            start=self.phase * 2, extent=68,
            style="arc", outline=CYAN, width=2
        )

        pulse = 8 + (self.phase % 24)
        canvas.create_oval(
            cx-pulse, cy-pulse, cx+pulse, cy+pulse,
            outline=BLUE, width=2
        )
        canvas.create_oval(
            cx-4, cy-4, cx+4, cy+4, fill=CYAN, outline=""
        )

        canvas.create_text(
            cx, cy + radius + 27, text="JARVIS CORE  •  READY",
            fill=CYAN, font=(MONO, 9, "bold")
        )
        canvas.create_text(
            cx, height - 25, text="VOICE  /  TEXT  /  DESKTOP ACTIONS",
            fill=MUTED, font=(MONO, 8)
        )

    def _animate_radar(self):
        self.phase = (self.phase + 3) % 360
        self._draw_radar()
        self.root.after(90, self._animate_radar)

    def run(self):
        self.root.mainloop()


def run():
    JarvisDashboard().run()






