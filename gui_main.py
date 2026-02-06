import customtkinter as ctk
import os
from dotenv import load_dotenv
from icloud_manager import ICloudManager
from ai_engine import AIEngine
import datetime
import threading
import folium
import webbrowser

# Load environment variables
load_dotenv()

class HackerAssistantGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NEURAL_LINK - Hacker Assistant & Device Center")
        self.geometry("1100x750")

        # Set theme
        ctk.set_appearance_mode("dark")
        self.colors = {
            "bg": "#0a0a0a",
            "primary": "#00FF41",  # Matrix/Neon Green
            "secondary": "#003B00",
            "accent": "#FFB000",   # Amber
            "text": "#00FF41"
        }

        # Modules
        self.icloud = ICloudManager(os.getenv("ICLOUD_EMAIL"), os.getenv("ICLOUD_PASSWORD"))
        self.ai = AIEngine()

        self.setup_ui()
        self.log_message("SYSTEM INITIALIZED. NEURAL_LINK ACTIVE.")
        self.start_fake_logs()

    def setup_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color="#111111")
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.logo_label = ctk.CTkLabel(self.sidebar, text="NEURAL_LINK v1.1", font=ctk.CTkFont(family="Courier", size=20, weight="bold"), text_color=self.colors["primary"])
        self.logo_label.pack(pady=20, padx=10)

        self.ai_btn = self.create_sidebar_button("🤖 AI_CHAT", "ai")
        self.icloud_btn = self.create_sidebar_button("📱 DEVICE_MGR", "icloud")
        self.sys_btn = self.create_sidebar_button("⚙️ SYS_CONTROL", "system")
        self.settings_btn = self.create_sidebar_button("🛠️ SETTINGS", "settings")

        # Main Panel
        self.main_container = ctk.CTkFrame(self, fg_color=self.colors["bg"])
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        self.frames = {}
        self.setup_ai_frame()
        self.setup_icloud_frame()
        self.setup_system_frame()
        self.setup_settings_frame()

        self.show_frame("ai")

        # Log Panel
        self.log_panel = ctk.CTkTextbox(self, height=150, fg_color="#000000", text_color=self.colors["primary"], font=ctk.CTkFont(family="Consolas", size=12))
        self.log_panel.grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 10))
        self.log_panel.configure(state="disabled")

    def create_sidebar_button(self, text, frame_name):
        btn = ctk.CTkButton(self.sidebar, text=text, command=lambda: self.show_frame(frame_name), fg_color="transparent", border_width=1, border_color=self.colors["primary"], text_color=self.colors["primary"], hover_color=self.colors["secondary"])
        btn.pack(pady=10, padx=20, fill="x")
        return btn

    def setup_ai_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["ai"] = frame

        self.chat_history = ctk.CTkTextbox(frame, fg_color="#050505", text_color=self.colors["primary"], font=ctk.CTkFont(family="Consolas", size=14), border_width=1, border_color=self.colors["secondary"])
        self.chat_history.pack(pady=10, padx=10, fill="both", expand=True)
        self.chat_history.configure(state="disabled")

        self.input_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.input_frame.pack(fill="x", side="bottom", pady=5)

        self.voice_btn = ctk.CTkButton(self.input_frame, text="🎤", width=40, command=self.start_voice_input, fg_color=self.colors["secondary"], text_color=self.colors["primary"])
        self.voice_btn.pack(side="left", padx=(10, 5))

        self.ai_input = ctk.CTkEntry(self.input_frame, placeholder_text="Enter command...", fg_color="#000000", border_color=self.colors["primary"], text_color=self.colors["primary"])
        self.ai_input.pack(side="left", fill="x", expand=True, padx=5)
        self.ai_input.bind("<Return>", lambda e: self.send_ai_message())

        self.send_btn = ctk.CTkButton(self.input_frame, text="RUN", width=60, command=self.send_ai_message, fg_color=self.colors["secondary"], text_color=self.colors["primary"])
        self.send_btn.pack(side="right", padx=(5, 10))

    def setup_icloud_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["icloud"] = frame

        self.icloud_title = ctk.CTkLabel(frame, text="iCLOUD DEVICE MANAGEMENT", font=ctk.CTkFont(family="Courier", size=18, weight="bold"), text_color=self.colors["accent"])
        self.icloud_title.pack(pady=10)

        self.login_btn = ctk.CTkButton(frame, text="INITIALIZE_CONNECTION", command=self.icloud_login, fg_color=self.colors["secondary"], border_width=1, border_color=self.colors["accent"], text_color=self.colors["accent"])
        self.login_btn.pack(pady=10)

        self.device_list_frame = ctk.CTkScrollableFrame(frame, label_text="Detected Devices", fg_color="#050505", label_text_color=self.colors["accent"])
        self.device_list_frame.pack(pady=10, padx=20, fill="both", expand=True)

    def setup_system_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["system"] = frame
        self.sys_title = ctk.CTkLabel(frame, text="SYSTEM DIAGNOSTICS", font=ctk.CTkFont(family="Courier", size=18, weight="bold"), text_color=self.colors["primary"])
        self.sys_title.pack(pady=10)

        diag_text = "CPU_LOAD: 12%\nMEM_USAGE: 4.2GB / 16GB\nNETWORK_STATUS: ENCRYPTED\nUPLINK: ACTIVE\n..."
        self.diag_label = ctk.CTkLabel(frame, text=diag_text, font=ctk.CTkFont(family="Consolas", size=14), text_color=self.colors["primary"], justify="left")
        self.diag_label.pack(pady=20)

    def setup_settings_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["settings"] = frame
        self.settings_title = ctk.CTkLabel(frame, text="CONFIG_MODES", font=ctk.CTkFont(family="Courier", size=18, weight="bold"), text_color=self.colors["primary"])
        self.settings_title.pack(pady=10)

        self.email_label = ctk.CTkLabel(frame, text="iCloud Email:", text_color=self.colors["primary"])
        self.email_label.pack(pady=(20, 0))
        self.email_entry = ctk.CTkEntry(frame, placeholder_text="email@icloud.com", width=300)
        self.email_entry.pack(pady=5)
        self.email_entry.insert(0, os.getenv("ICLOUD_EMAIL") or "")

        self.save_btn = ctk.CTkButton(frame, text="SAVE_CONFIG", command=lambda: self.log_message("CONFIG_SAVED"), fg_color=self.colors["secondary"])
        self.save_btn.pack(pady=20)

    def show_frame(self, name):
        for frame in self.frames.values():
            frame.pack_forget()
        self.frames[name].pack(fill="both", expand=True)

    def log_message(self, message):
        timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")
        self.log_panel.configure(state="normal")
        self.log_panel.insert("end", f"{timestamp} {message}\n")
        self.log_panel.see("end")
        self.log_panel.configure(state="disabled")

    def start_fake_logs(self):
        import random
        fake_messages = [
            "SCANNING_PORT_8080...",
            "ENCRYPTING_PACKETS...",
            "BYPASSING_FIREWALL...",
            "ACCESSING_LOCAL_DATABASE...",
            "UPLINK_STABLE",
            "DECRYPTING_TOKEN_J82...",
            "ANONYMOUS_PROXY_ACTIVE",
            "PINGING_CORE_SERVER...",
            "HANDSHAKE_COMPLETE"
        ]
        def run_logs():
            while True:
                import time
                time.sleep(random.randint(5, 15))
                self.after(0, lambda: self.log_message(random.choice(fake_messages)))

        threading.Thread(target=run_logs, daemon=True).start()

    def start_voice_input(self):
        self.log_message("INITIALIZING_VOICE_RECOGNITION...")
        def record():
            text = self.ai.listen()
            if text:
                self.after(0, lambda: self.ai_input.insert(0, text))
                self.after(0, self.send_ai_message)
            else:
                self.after(0, lambda: self.log_message("VOICE_INPUT_FAILED"))

        threading.Thread(target=record).start()

    def send_ai_message(self):
        msg = self.ai_input.get()
        if not msg: return
        self.ai_input.delete(0, "end")

        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"> USER: {msg}\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")

        self.log_message(f"AI_REQUEST: {msg}")

        def process():
            response = self.ai.chat(msg)
            self.after(0, lambda: self.display_ai_response(response))

        threading.Thread(target=process).start()

    def display_ai_response(self, response):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"> NEURAL_LINK: {response}\n\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")
        self.log_message("AI_RESPONSE_RECEIVED")
        self.ai.speak(response)

    def icloud_login(self):
        self.log_message("ATTEMPTING iCLOUD AUTHENTICATION...")
        success, msg = self.icloud.login()
        if success:
            self.log_message("AUTH_SUCCESS")
            if self.icloud.requires_2fa():
                self.log_message("2FA_REQUIRED_INPUT_CODE")
                self.show_2fa_input()
            else:
                self.populate_devices()
        else:
            self.log_message(f"AUTH_FAILED: {msg}")

    def show_2fa_input(self):
        dialog = ctk.CTkInputDialog(text="Enter 2FA Code:", title="iCloud 2FA")
        code = dialog.get_input()
        if code:
            success, msg = self.icloud.validate_2fa_code(code)
            if success:
                self.log_message("2FA_VALIDATED")
                self.populate_devices()
            else:
                self.log_message(f"2FA_FAILED: {msg}")

    def populate_devices(self):
        # Clear existing
        for widget in self.device_list_frame.winfo_children():
            widget.destroy()

        devices = self.icloud.get_devices()
        for device in devices:
            dev_frame = ctk.CTkFrame(self.device_list_frame, fg_color="#111111", border_width=1, border_color=self.colors["secondary"])
            dev_frame.pack(pady=5, padx=5, fill="x")

            name = device.display_name
            lbl = ctk.CTkLabel(dev_frame, text=f"DEVICE: {name}", text_color=self.colors["primary"])
            lbl.pack(side="left", padx=10)

            ping_btn = ctk.CTkButton(dev_frame, text="PING", width=50, command=lambda d=device: self.ping_device(d), fg_color=self.colors["secondary"])
            ping_btn.pack(side="right", padx=5)

            map_btn = ctk.CTkButton(dev_frame, text="MAP", width=50, command=lambda d=device: self.show_on_map(d), fg_color=self.colors["accent"], text_color="#000000")
            map_btn.pack(side="right", padx=5)

    def ping_device(self, device):
        self.log_message(f"PINGING_DEVICE: {device.display_name}")
        success, msg = self.icloud.play_sound(device)
        self.log_message(msg)

    def show_on_map(self, device):
        self.log_message(f"GENERATING_MAP: {device.display_name}")
        location = self.icloud.get_device_location(device)
        if location:
            lat, lon, acc = location
            self.log_message(f"COORDS: {lat}, {lon}")

            # Generate Folium Map
            m = folium.Map(location=[lat, lon], zoom_start=15)
            folium.Marker([lat, lon], popup=device.display_name).add_to(m)
            map_file = "device_location.html"
            m.save(map_file)

            # Open in browser
            webbrowser.open('file://' + os.path.realpath(map_file))
            self.log_message("MAP_OPENED_IN_BROWSER")
        else:
            self.log_message("LOCATION_UNAVAILABLE")

if __name__ == "__main__":
    app = HackerAssistantGUI()
    try:
        app.mainloop()
    except Exception as e:
        print(f"GUI Error: {e}")
