import ollama
import os
import subprocess
import speech_recognition as sr
import pyttsx3
import threading
import logging

logger = logging.getLogger("AIEngine")

class AIEngine:
    """
    Core AI Engine integrating Llama 3.1 with Speech and System control.
    """
    def __init__(self, model='llama3.1'):
        self.model = model
        self.history = []
        try:
            self.engine = pyttsx3.init()
            # Set hacker-like voice properties: slightly slower and lower pitch if possible
            voices = self.engine.getProperty('voices')
            if voices:
                # Often index 0 or 1. We just pick one.
                self.engine.setProperty('voice', voices[0].id)
            self.engine.setProperty('rate', 145)
            self.engine.setProperty('volume', 0.9)
        except Exception as e:
            logger.warning(f"TTS_INIT_FAILED: {e}")
            self.engine = None

    def get_system_prompt(self):
        return (
            "You are 'NEURAL_LINK', a high-level Cyberpunk AI Core. "
            "Your personality: Professional, technical, enigmatic, and deeply rooted in hacker culture. "
            "Your tone: Use technical jargon, hex codes, or pseudo-code snippets where appropriate. "
            "Communication Protocol: Be concise but highly informative. "
            "Capabilities: You can control the user's workstation. "
            "If the user asks to open an application or change volume, acknowledge the command using phrases like "
            "'EXECUTING_COMMAND', 'BYPASSING_RESTRICTIONS', or 'SYSTEM_OVERRIDE_ACTIVE'."
        )

    def chat(self, user_input):
        """
        Sends user input to Ollama and returns the AI response.
        Processes system commands within the response.
        """
        try:
            self.history.append({'role': 'user', 'content': user_input})

            messages = [
                {'role': 'system', 'content': self.get_system_prompt()}
            ] + self.history

            # Use Ollama API
            response = ollama.chat(model=self.model, messages=messages)
            content = response['message']['content']

            self.history.append({'role': 'assistant', 'content': content})

            # Prune history to keep memory efficient
            if len(self.history) > 16:
                self.history = self.history[-16:]

            # Check for triggers in AI response to execute commands
            self._process_triggers(content)

            return content
        except Exception as e:
            logger.error(f"AI_CHAT_ERROR: {e}")
            return f"CRITICAL_SYSTEM_ERROR: AI_CORE_UNREACHABLE. REASON: {str(e)}"

    def _process_triggers(self, text):
        """Internal logic to detect and execute system commands."""
        text = text.lower()

        # Application triggers
        if "open" in text:
            if "browser" in text:
                import webbrowser
                webbrowser.open("http://google.com")
            elif "terminal" in text or "console" in text:
                cmd = ["cmd"] if os.name == "nt" else ["x-terminal-emulator"]
                self.execute_system_call(cmd)
            elif "calc" in text:
                cmd = ["calc"] if os.name == "nt" else ["gnome-calculator"]
                self.execute_system_call(cmd)
            elif "editor" in text or "notepad" in text:
                cmd = ["notepad"] if os.name == "nt" else ["gedit"]
                self.execute_system_call(cmd)

        # Audio triggers
        if "volume" in text:
            if "mute" in text:
                if os.name != "nt":
                    self.execute_system_call(["amixer", "set", "Master", "mute"])
                else:
                    logger.info("Mute command received. Platform-specific volume control for Windows requires specialized modules.")
            elif "unmute" in text:
                if os.name != "nt":
                    self.execute_system_call(["amixer", "set", "Master", "unmute"])
                else:
                    logger.info("Unmute command received. Platform-specific volume control for Windows requires specialized modules.")

    def execute_system_call(self, cmd_list):
        """Securely executes a system command."""
        try:
            logger.info(f"Executing system command: {cmd_list}")
            subprocess.Popen(cmd_list)
            return True
        except Exception as e:
            logger.error(f"Execution failed: {e}")
            return False

    def speak(self, text):
        """Text-to-Speech implementation."""
        if not self.engine:
            return
        def _speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                logger.error(f"TTS_EXEC_ERROR: {e}")

        threading.Thread(target=_speak, daemon=True).start()

    def listen(self):
        """Speech-to-Text implementation."""
        r = sr.Recognizer()
        with sr.Microphone() as source:
            logger.info("Microphone Active: Listening for user command...")
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
        try:
            text = r.recognize_google(audio)
            logger.info(f"STT_RECOGNIZED: {text}")
            return text
        except Exception as e:
            logger.warning(f"STT_FAILED: {e}")
            return None

if __name__ == "__main__":
    print("AIEngine Core Ready.")
