# NEURAL_LINK_OS v3.0

Professional Cyberpunk AI Assistant & Device Management Center.

## Features
- **Neural Core (AI)**: Integrated with Ollama (Llama 3.1) for advanced conversational control.
- **iCloud Command**: Full Find My integration, 2FA support, and real-time GPS tracking on a professional map.
- **Secure Vault**: AES-encrypted local storage for sensitive credentials.
- **System Control**: Direct workstation modulation (App launching, Volume control).
- **Hacker Interface**: Detailed terminal logs, neon aesthetic, and iconic sidebar navigation.

## Setup
1. Install dependencies:
   ```bash
   pip install customtkinter ollama pyicloud tkintermapview Pillow psutil cryptography speechrecognition pyttsx3
   ```
2. Configure `.env` with `ICLOUD_EMAIL` and `ICLOUD_PASSWORD`.
3. Ensure Ollama is running with `llama3.1`.
4. Launch with `python gui_main.py`.
