"""
Winto Bot — Neon Holographic Voice Assistant v4
Wintozo Corporation 2026
"""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path
from typing import Any

import customtkinter as ctk
from PIL import Image
import pyttsx3
import speech_recognition as sr
import wikipedia
import sounddevice as sd

from ui_styles import apply_theme, COLORS, FONTS, CORNER_RADIUS

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
KNOWLEDGE_PATH = PROJECT_DIR / "shared" / "knowledge.json"
HISTORY_PATH = BASE_DIR / "history.json"
ICONS_DIR = PROJECT_DIR / "icons"

# Icons
LOGO_IMG = ctk.CTkImage(Image.open(ICONS_DIR / "logo.jpg"), size=(55, 55))
MIC_IMG = ctk.CTkImage(Image.open(ICONS_DIR / "project_system" / "microphone.jpeg"), size=(35, 35))
SEND_IMG = ctk.CTkImage(Image.open(ICONS_DIR / "project_system" / "cnopka_otpravit.jpg"), size=(35, 35))

def load_knowledge() -> dict[str, Any]:
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

KNOWLEDGE = load_knowledge()

class TTSManager:
    def __init__(self) -> None:
        try:
            self.engine = pyttsx3.init(driverName="sapi5")
            voices = self.engine.getProperty("voices")
            selected = None
            for voice in voices:
                v = voice.name.lower()
                if "irina" in v:
                    selected = voice.id
                    break
                elif "russian" in v or "ru" in v:
                    selected = voice.id
            if selected:
                self.engine.setProperty("voice", selected)
            self.engine.setProperty("rate", 185)
            self.engine.setProperty("volume", 1.0)
        except Exception as e:
            print(f"TTS Error: {e}")

    def clean(self, text: str) -> str:
        return re.sub(r"https?://\S+", KNOWLEDGE["tts"]["url_replacement"], text)

    def speak(self, text: str) -> None:
        try:
            self.engine.say(self.clean(text))
            self.engine.runAndWait()
        except:
            pass

    def speak_async(self, text: str) -> None:
        threading.Thread(target=self.speak, args=(text,), daemon=True).start()

class STTManager:
    def __init__(self) -> None:
        self.recognizer = sr.Recognizer()
        self.rate = 16000

    def listen(self) -> str | None:
        try:
            rec = sd.rec(int(4 * self.rate), samplerate=self.rate, channels=1, dtype="int16")
            sd.wait()
            audio = sr.AudioData(rec.tobytes(), self.rate, 2)
            return self.recognizer.recognize_google(audio, language="ru-RU")
        except:
            return None

class ChatUI(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("WINTO BOT")
        self.geometry("1000x750")
        self.configure(fg_color=COLORS["bg"])
        apply_theme()

        self.tts = TTSManager()
        self.stt = STTManager()
        self.auto_voice = False
        self.is_listening = False

        self.setup_ui()
        self.show_welcome()

    def setup_ui(self) -> None:
        # Header
        hdr = ctk.CTkFrame(self, height=90, corner_radius=20, fg_color=COLORS["surface"],
                           border_width=2, border_color=COLORS["neon_pink"])
        hdr.pack(fill="x", padx=20, pady=20)
        hdr.pack_propagate(False)

        ctk.CTkLabel(hdr, image=LOGO_IMG, text="").pack(side="left", padx=15)
        ctk.CTkLabel(hdr, text="WINTO BOT", font=FONTS["header"],
                     text_color=COLORS["neon_pink"]).pack(side="left", padx=10)

        # Voice toggle
        self.btn_voice = ctk.CTkButton(hdr, text="VOICE", width=100, height=50,
                                       corner_radius=15, fg_color="#2a0044",
                                       hover_color=COLORS["neon_pink"],
                                       font=FONTS["body"],
                                       command=self.toggle_voice)
        self.btn_voice.pack(side="right", padx=10)

        # Mic button (large)
        self.btn_mic = ctk.CTkButton(hdr, image=MIC_IMG, text="", width=60, height=60,
                                     corner_radius=30, fg_color="#002a44",
                                     hover_color=COLORS["neon_cyan"],
                                     command=self.start_mic)
        self.btn_mic.pack(side="right", padx=10)

        # Chat
        self.chat_frame = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                                  scrollbar_button_color=COLORS["neon_pink"])
        self.chat_frame.pack(fill="both", expand=True, padx=20, pady=0)

        # Input
        inp = ctk.CTkFrame(self, height=100, fg_color="transparent")
        inp.pack(fill="x", padx=20, pady=20)

        self.entry = ctk.CTkEntry(inp, placeholder_text="Введите запрос...",
                                  height=60, corner_radius=30, font=FONTS["body"],
                                  fg_color=COLORS["surface"],
                                  border_color=COLORS["neon_cyan"], border_width=2)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 15))
        self.entry.bind("<Return>", lambda e: self.send())

        # Send button (large)
        self.btn_send = ctk.CTkButton(inp, image=SEND_IMG, text="", width=70, height=70,
                                      corner_radius=35, fg_color=COLORS["neon_pink"],
                                      hover_color=COLORS["primary_hover"],
                                      command=self.send)
        self.btn_send.pack(side="right")

    def show_welcome(self) -> None:
        welcome = KNOWLEDGE.get("welcome", {}).get("desktop", "Добро пожаловать в Winto Bot!")
        self.add_message("bot", welcome)

    def toggle_voice(self):
        self.auto_voice = not self.auto_voice
        self.btn_voice.configure(
            fg_color=COLORS["neon_pink"] if self.auto_voice else "#2a0044",
            text="VOICE ON" if self.auto_voice else "VOICE"
        )

    def start_mic(self):
        if self.is_listening:
            return
        self.is_listening = True
        self.btn_mic.configure(state="disabled", fg_color="#440000")
        self.add_message("bot", "[Слушаю...]")
        threading.Thread(target=self._mic_thread, daemon=True).start()

    def _mic_thread(self):
        text = self.stt.listen()
        self.after(0, lambda: self.btn_mic.configure(state="normal", fg_color="#002a44"))
        if text:
            self.after(0, lambda: self.entry.insert(0, text))
            self.after(200, self.send)
        else:
            self.after(0, lambda: self.add_message("bot", "[Не распознано. Повторите.]"))
        self.is_listening = False

    def add_message(self, role: str, text: str):
        is_bot = role == "bot"
        color = COLORS["surface"] if is_bot else COLORS["neon_pink"]
        align = "w" if is_bot else "e"

        frame = ctk.CTkFrame(self.chat_frame, fg_color=color, corner_radius=20)
        frame.pack(anchor=align, pady=10, padx=10)

        ctk.CTkLabel(frame, text=text, font=FONTS["message"], text_color="#ffffff",
                     wraplength=600, justify="left", padx=20, pady=15).pack()

        self.after(100, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))

    def send(self):
        query = self.entry.get().strip()
        if not query:
            return
        self.entry.delete(0, "end")
        self.add_message("user", query)

        response = self.process_logic(query)
        self.add_message("bot", response)

        if self.auto_voice:
            self.tts.speak_async(response)

    def process_logic(self, text: str) -> str:
        text = text.lower()
        if "что такое" in text or "кто такой" in text:
            q = text.replace("что такое", "").replace("кто такой", "").strip()
            try:
                wikipedia.set_lang("ru")
                return wikipedia.summary(q, sentences=2)
            except:
                return "Информация не найдена."
        for k, v in KNOWLEDGE["corporate"].items():
            if k.lower() in text:
                return v
        return "Я вас слушаю. Спросите о проектах Wintozo или 'что такое [тема]'."

if __name__ == "__main__":
    app = ChatUI()
    app.mainloop()