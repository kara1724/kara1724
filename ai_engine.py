import ollama
import os
import subprocess
import speech_recognition as sr
import pyttsx3
import threading

class AIEngine:
    def __init__(self, model='llama3.1'):
        self.model = model
        try:
            self.engine = pyttsx3.init()
            # Set hacker-like voice properties
            voices = self.engine.getProperty('voices')
            if voices:
                self.engine.setProperty('voice', voices[0].id)
            self.engine.setProperty('rate', 150)
        except Exception as e:
            print(f"Warning: TTS initialization failed: {e}")
            self.engine = None

    def chat(self, prompt):
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'system', 'content': 'You are a Hacker/Cyberpunk themed AI Assistant. Your tone is professional, technical, and slightly mysterious. Use hacker terminology when appropriate.'},
                {'role': 'user', 'content': prompt},
            ])
            content = response['message']['content']
            self.check_for_system_commands(content)
            return content
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

    def check_for_system_commands(self, text):
        # Very basic command extraction logic
        # In a real scenario, this would be more sophisticated or use function calling
        text = text.lower()
        if "open calculator" in text:
            cmd = ["calc"] if os.name == "nt" else ["gnome-calculator"]
            self.execute_command(cmd)
        elif "open terminal" in text:
            cmd = ["cmd"] if os.name == "nt" else ["x-terminal-emulator"]
            self.execute_command(cmd)
        elif "mute volume" in text:
            if os.name == "nt":
                # Windows mute (needs specialized library or complex powershell)
                pass
            else:
                self.execute_command(["amixer", "set", "Master", "mute"])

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
    # Test stub
    ai = AIEngine()
    # Note: This will fail if Ollama is not running, so we wrap it.
    print("AI Engine initialized. (Requires Ollama for full functionality)")
