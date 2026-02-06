import ollama
import os
import subprocess
import speech_recognition as sr
import pyttsx3
import threading

class AIEngine:
    def __init__(self, model='llama3.1'):
        self.model = model
        self.history = []
        try:
            self.engine = pyttsx3.init()
            voices = self.engine.getProperty('voices')
            if voices:
                self.engine.setProperty('voice', voices[0].id)
            self.engine.setProperty('rate', 150)
        except Exception as e:
            print(f"Warning: TTS initialization failed: {e}")
            self.engine = None

    def chat(self, prompt):
        try:
            self.history.append({'role': 'user', 'content': prompt})

            # System instruction to maintain hacker persona
            messages = [
                {'role': 'system', 'content': 'You are a Hacker/Cyberpunk themed AI Assistant. Your tone is professional, technical, and slightly mysterious. Use hacker terminology when appropriate. You can trigger system commands by including keywords like "open calc", "open browser", or "mute volume" in your responses.'}
            ] + self.history

            response = ollama.chat(model=self.model, messages=messages)
            content = response['message']['content']

            self.history.append({'role': 'assistant', 'content': content})

            # Keep history manageable
            if len(self.history) > 20:
                self.history = self.history[-20:]

            self.check_for_system_commands(content)
            return content
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

    def check_for_system_commands(self, text):
        text = text.lower()
        if "open calc" in text:
            cmd = ["calc"] if os.name == "nt" else ["gnome-calculator"]
            self.execute_command(cmd)
        elif "open notepad" in text or "open editor" in text:
            cmd = ["notepad"] if os.name == "nt" else ["gedit"]
            self.execute_command(cmd)
        elif "open browser" in text:
            import webbrowser
            webbrowser.open("http://google.com")
        elif "mute volume" in text:
            if os.name != "nt":
                self.execute_command(["amixer", "set", "Master", "mute"])
        elif "unmute volume" in text:
            if os.name != "nt":
                self.execute_command(["amixer", "set", "Master", "unmute"])

    def execute_command(self, cmd_list):
        try:
            subprocess.Popen(cmd_list)
            return True
        except Exception:
            return False

    def speak(self, text):
        if not self.engine:
            return
        def _speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=_speak).start()

    def listen(self):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            audio = r.listen(source)
        try:
            text = r.recognize_google(audio)
            return text
        except Exception:
            return None

if __name__ == "__main__":
    ai = AIEngine()
    print("AI Engine initialized with history support.")
