import customtkinter as ctk
import os
import datetime
import threading
import random
import time
import logging
from tkintermapview import TkinterMapView
from PIL import Image, ImageTk
from dotenv import load_dotenv

# Modules
from icloud_manager import ICloudManager
from ai_engine import AIEngine
from vault_manager import VaultManager

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NEURAL_LINK_OS")

# Load environment
load_dotenv()

class NeuralLinkOS(ctk.CTk):
    """
    Main Application Window: NEURAL_LINK Cybernetic Interface.
    """
    def __init__(self):
        super().__init__()

        # System Identity
        self.title("NEURAL_LINK_OS v3.0 // SECURE_ACCESS")
        self.geometry("1300x850")
        self.protocol("WM_DELETE_WINDOW", self.on_shutdown)

        # Style Definitions (Cyberpunk Aesthetic)
        self.colors = {
            "bg": "#020202",
            "sidebar": "#050505",
            "active": "#101010",
            "matrix": "#00FF41",
            "neon_cyan": "#00F3FF",
            "neon_amber": "#FFB000",
            "neon_red": "#FF003C",
            "border": "#1A1A1A"
        }

        # Module Initialization
        self.icloud = ICloudManager(os.getenv("ICLOUD_EMAIL"), os.getenv("ICLOUD_PASSWORD"))
        self.ai = AIEngine()
        self.vault = VaultManager()

        # UI State
        self.current_frame = None
        self.nav_buttons = {}

        # Setup Core Layout
        self.setup_main_layout()
        self.init_subsystems()

        # Start Background Services
        self.start_system_logs()
        self.log_event("OS_KERNEL_LOADED: MEMORY_CHECK_OK.")
        self.log_event("SECURE_UPLINK_ESTABLISHED: ENCRYPTION_ACTIVE.")

    def setup_main_layout(self):
        """Builds the primary grid and sidebar."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. VERTICAL SIDEBAR
        self.sidebar_frame = ctk.CTkFrame(self, width=120, corner_radius=0, fg_color=self.colors["sidebar"], border_width=1, border_color=self.colors["border"])
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.os_logo = ctk.CTkLabel(self.sidebar_frame, text="[NL]", font=ctk.CTkFont(family="Courier", size=26, weight="bold"), text_color=self.colors["matrix"])
        self.os_logo.pack(pady=40)

        # Navigation Components
        self.create_nav_item("🤖\nAI_CORE", "ai", self.colors["matrix"])
        self.create_nav_item("📱\niCLOUD", "icloud", self.colors["neon_amber"])
        self.create_nav_item("⚙️\nSYSTEM", "system", self.colors["neon_cyan"])
        self.create_nav_item("🔐\nVAULT", "vault", self.colors["neon_red"])

        # 2. MAIN VIEWPORT
        self.viewport = ctk.CTkFrame(self, fg_color=self.colors["bg"], corner_radius=0)
        self.viewport.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.viewport.grid_columnconfigure(0, weight=1)
        self.viewport.grid_rowconfigure(0, weight=1)

        # 3. TERMINAL LOG PANEL (Bottom)
        self.terminal_frame = ctk.CTkFrame(self, height=180, fg_color="#000000", border_width=1, border_color=self.colors["border"])
        self.terminal_frame.grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 10))

        self.terminal_output = ctk.CTkTextbox(self.terminal_frame, height=160, fg_color="transparent", text_color=self.colors["matrix"], font=ctk.CTkFont(family="Consolas", size=12))
        self.terminal_output.pack(fill="both", expand=True, padx=10, pady=5)
        self.terminal_output.configure(state="disabled")

    def create_nav_item(self, text, frame_key, color):
        """Creates a sidebar navigation button."""
        btn = ctk.CTkButton(
            self.sidebar_frame, text=text, width=100, height=85,
            fg_color="transparent", border_width=1, border_color=self.colors["border"],
            text_color=color, hover_color=self.colors["active"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.switch_frame(frame_key)
        )
        btn.pack(pady=12, padx=10)
        self.nav_buttons[frame_key] = btn

    def init_subsystems(self):
        """Initializes all frame components."""
        self.frames = {
            "ai": self.build_ai_frame(),
            "icloud": self.build_icloud_frame(),
            "system": self.build_system_frame(),
            "vault": self.build_vault_frame()
        }
        self.switch_frame("ai")

    # --- FRAME BUILDERS ---

    def build_ai_frame(self):
        f = ctk.CTkFrame(self.viewport, fg_color="transparent")

        # Chat Header
        header = ctk.CTkLabel(f, text=">>> NEURAL_CORE_STREAM // ACCESS_GRANTED", font=ctk.CTkFont(family="Courier", size=16), text_color=self.colors["matrix"])
        header.pack(pady=(10, 5), anchor="w", padx=20)

        self.chat_display = ctk.CTkTextbox(f, fg_color="#050505", text_color=self.colors["matrix"], font=ctk.CTkFont(family="Consolas", size=14), border_width=1, border_color=self.colors["border"])
        self.chat_display.pack(pady=10, padx=20, fill="both", expand=True)
        self.chat_display.configure(state="disabled")

        # Input Interface
        input_container = ctk.CTkFrame(f, fg_color="transparent")
        input_container.pack(fill="x", side="bottom", pady=20, padx=20)

        self.mic_btn = ctk.CTkButton(input_container, text="🎤", width=50, height=50, fg_color="#111111", border_width=1, border_color=self.colors["matrix"], command=self.voice_input_trigger)
        self.mic_btn.pack(side="left", padx=(0, 10))

        self.user_entry = ctk.CTkEntry(input_container, placeholder_text="Enter system command...", height=50, fg_color="#000000", border_color=self.colors["matrix"], text_color=self.colors["matrix"], font=ctk.CTkFont(family="Consolas"))
        self.user_entry.pack(side="left", fill="x", expand=True)
        self.user_entry.bind("<Return>", lambda e: self.send_to_ai())

        self.send_btn = ctk.CTkButton(input_container, text="RUN", width=100, height=50, fg_color=self.colors["matrix"], text_color="#000000", font=ctk.CTkFont(weight="bold"), command=self.send_to_ai)
        self.send_btn.pack(side="right", padx=(10, 0))

        return f

    def build_icloud_frame(self):
        f = ctk.CTkFrame(self.viewport, fg_color="transparent")
        f.grid_columnconfigure(0, weight=2)
        f.grid_columnconfigure(1, weight=3)
        f.grid_rowconfigure(0, weight=1)

        # Device Selection Pane
        list_pane = ctk.CTkFrame(f, fg_color="#080808", border_width=1, border_color=self.colors["border"])
        list_pane.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        ctk.CTkLabel(list_pane, text="ASSOCIATED_DEVICES", font=ctk.CTkFont(weight="bold"), text_color=self.colors["neon_amber"]).pack(pady=15)

        self.device_scroller = ctk.CTkScrollableFrame(list_pane, fg_color="transparent")
        self.device_scroller.pack(fill="both", expand=True, padx=10, pady=5)

        self.sync_btn = ctk.CTkButton(list_pane, text="SYNCHRONIZE_DATA", height=40, fg_color=self.colors["neon_amber"], text_color="#000000", command=self.icloud_auth_flow)
        self.sync_btn.pack(pady=20, padx=20, fill="x")

        # Map Visualization Pane
        map_pane = ctk.CTkFrame(f, fg_color="#000000", border_width=1, border_color=self.colors["neon_amber"])
        map_pane.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.map_view = TkinterMapView(map_pane, corner_radius=0)
        self.map_view.pack(fill="both", expand=True)
        self.map_view.set_tile_server("https://mt0.google.com/vt/lyrs=m&hl=en&x={x}&y={y}&z={z}&s=Ga", max_zoom=22) # Google Maps styled
        self.map_view.set_zoom(2)

        return f

    def build_system_frame(self):
        f = ctk.CTkFrame(self.viewport, fg_color="transparent")

        ctk.CTkLabel(f, text="SYSTEM_CONTROL_CENTER", font=ctk.CTkFont(family="Courier", size=22, weight="bold"), text_color=self.colors["neon_cyan"]).pack(pady=30)

        ctrl_grid = ctk.CTkFrame(f, fg_color="#080808", border_width=1, border_color=self.colors["border"])
        ctrl_grid.pack(pady=10, padx=50, fill="both", expand=True)

        # Application Launchers
        app_section = ctk.CTkLabel(ctrl_grid, text="[ APPLICATION_LAUNCHERS ]", text_color=self.colors["neon_cyan"])
        app_section.pack(pady=(20, 10))

        btn_row = ctk.CTkFrame(ctrl_grid, fg_color="transparent")
        btn_row.pack(pady=10)

        self.create_app_btn(btn_row, "TERMINAL", lambda: self.ai.execute_system_call(["cmd"] if os.name == "nt" else ["x-terminal-emulator"]))
        self.create_app_btn(btn_row, "BROWSER", lambda: self.open_browser())
        self.create_app_btn(btn_row, "CALCULATOR", lambda: self.ai.execute_system_call(["calc"] if os.name == "nt" else ["gnome-calculator"]))

        # Volume Control
        vol_section = ctk.CTkLabel(ctrl_grid, text="[ AUDIO_MODULATION ]", text_color=self.colors["neon_cyan"])
        vol_section.pack(pady=(40, 10))

        vol_row = ctk.CTkFrame(ctrl_grid, fg_color="transparent")
        vol_row.pack(pady=10)

        ctk.CTkButton(vol_row, text="MUTE_SYSTEM", fg_color=self.colors["neon_red"], text_color="#FFFFFF", command=lambda: self.ai.execute_system_call(["amixer", "set", "Master", "mute"] if os.name != "nt" else [])).pack(side="left", padx=10)
        ctk.CTkButton(vol_row, text="UNMUTE_SYSTEM", fg_color=self.colors["matrix"], text_color="#000000", command=lambda: self.ai.execute_system_call(["amixer", "set", "Master", "unmute"] if os.name != "nt" else [])).pack(side="left", padx=10)

        return f

    def open_browser(self):
        import webbrowser
        webbrowser.open("http://google.com")
        self.log_event("BROWSER_INITIATED: TARGET_GGL.")

    def create_app_btn(self, parent, name, cmd):
        ctk.CTkButton(parent, text=name, width=120, height=40, fg_color="transparent", border_width=1, border_color=self.colors["neon_cyan"], text_color=self.colors["neon_cyan"], command=cmd).pack(side="left", padx=10)

    def build_vault_frame(self):
        f = ctk.CTkFrame(self.viewport, fg_color="transparent")
        ctk.CTkLabel(f, text="SECURE_VAULT // ENCRYPTED_STORAGE", font=ctk.CTkFont(family="Courier", size=22, weight="bold"), text_color=self.colors["neon_red"]).pack(pady=30)

        input_pane = ctk.CTkFrame(f, fg_color="#080808", border_width=1, border_color=self.colors["neon_red"])
        input_pane.pack(pady=10, padx=50, fill="x")

        self.vault_lbl_entry = ctk.CTkEntry(input_pane, placeholder_text="ENTRY_LABEL", width=200, fg_color="#000000", border_color=self.colors["neon_red"])
        self.vault_lbl_entry.grid(row=0, column=0, padx=20, pady=20)

        self.vault_val_entry = ctk.CTkEntry(input_pane, placeholder_text="SECRET_CONTENT", width=250, show="*", fg_color="#000000", border_color=self.colors["neon_red"])
        self.vault_val_entry.grid(row=0, column=1, padx=20, pady=20)

        ctk.CTkButton(input_pane, text="LOCK_SECRET", fg_color=self.colors["neon_red"], text_color="#FFFFFF", command=self.vault_store).grid(row=0, column=2, padx=20, pady=20)

        self.vault_scroller = ctk.CTkScrollableFrame(f, fg_color="#080808", border_width=1, border_color=self.colors["border"])
        self.vault_scroller.pack(pady=20, padx=50, fill="both", expand=True)
        self.refresh_vault_display()

        return f

    # --- LOGIC & EVENTS ---

    def switch_frame(self, key):
        """Manages the switching between different functional frames."""
        if self.current_frame:
            self.frames[self.current_frame].pack_forget()

        self.current_frame = key
        self.frames[key].pack(fill="both", expand=True)

        # Update Nav Highlighting
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=self.colors["active"])
            else:
                btn.configure(fg_color="transparent")

        self.log_event(f"SUBSYSTEM_INITIALIZED: {key.upper()}_MODULE.")

    def log_event(self, message):
        """Displays messages in the terminal output with a timestamp."""
        ts = datetime.datetime.now().strftime("[%H:%M:%S]")
        self.terminal_output.configure(state="normal")
        self.terminal_output.insert("end", f"{ts} {message}\n")
        self.terminal_output.see("end")
        self.terminal_output.configure(state="disabled")

    def start_system_logs(self):
        """Background thread for generating simulated hacker data stream."""
        fake_data = [
            "SCANNING_SUBNET_IP_RANGE...", "HANDSHAKE_SYN_ACK_RECEIVED", "DECRYPTING_SSL_CERTIFICATE...",
            "ROTATING_PROXY_IPS...", "SQL_INJECTION_VULN_DETECTED", "BRUTE_FORCING_SSH_ROOT...",
            "ENCRYPTING_PAYLOAD...", "BYPASSING_DEP_PROTECTION...", "ACCESSING_KERNEL_MEMORY..."
        ]
        def run_logs():
            while True:
                time.sleep(random.randint(6, 15))
                self.after(0, lambda: self.log_event(f"TRACE: {random.choice(fake_data)}"))
        threading.Thread(target=run_logs, daemon=True).start()

    # AI Functions
    def send_to_ai(self):
        text = self.user_entry.get()
        if not text: return
        self.user_entry.delete(0, "end")

        self.update_chat(f"USER > {text}\n")
        self.log_event(f"AI_REQUEST_QUEUED: {text[:20]}...")

        def process():
            response = self.ai.chat(text)
            self.after(0, lambda: self.display_ai_response(response))
        threading.Thread(target=process).start()

    def display_ai_response(self, text):
        self.update_chat(f"NEURAL_LINK > {text}\n\n")
        self.ai.speak(text)
        self.log_event("AI_RESPONSE_RECEIVED.")

    def update_chat(self, message):
        self.chat_display.configure(state="normal")
        self.chat_display.insert("end", message)
        self.chat_display.see("end")
        self.chat_display.configure(state="disabled")

    def voice_input_trigger(self):
        self.log_event("VOICE_INPUT_SUBSYSTEM_ACTIVE...")
        def record():
            result = self.ai.listen()
            if result:
                self.after(0, lambda: self.user_entry.insert(0, result))
                self.after(0, self.send_to_ai)
            else:
                self.after(0, lambda: self.log_event("VOICE_INPUT_FAILED: TIMEOUT."))
        threading.Thread(target=record).start()

    # iCloud Functions
    def icloud_auth_flow(self):
        self.log_event("INITIATING_ICLOUD_HANDSHAKE...")
        success, msg = self.icloud.login()
        if success:
            if self.icloud.requires_2fa():
                self.show_2fa_dialog()
            else:
                self.refresh_icloud_devices()
        else:
            self.log_event(f"ICLOUD_AUTH_ERROR: {msg}")

    def show_2fa_dialog(self):
        dialog = ctk.CTkInputDialog(text="Enter 2FA Code:", title="SECURE_AUTH")
        code = dialog.get_input()
        if code:
            if self.icloud.validate_2fa_code(code)[0]:
                self.refresh_icloud_devices()
            else:
                self.log_event("2FA_VALIDATION_FAILED.")

    def refresh_icloud_devices(self):
        self.log_event("FETCHING_DEVICE_LIST...")
        devices = self.icloud.get_devices()
        for w in self.device_scroller.winfo_children(): w.destroy()

        for d in devices:
            box = ctk.CTkFrame(self.device_scroller, fg_color="#111111", border_width=1, border_color=self.colors["border"])
            box.pack(pady=5, fill="x")

            ctk.CTkLabel(box, text=d.display_name, text_color=self.colors["matrix"]).pack(side="left", padx=15)

            ctk.CTkButton(box, text="LOCATE", width=50, fg_color=self.colors["neon_cyan"], text_color="#000000", command=lambda dev=d: self.track_device(dev)).pack(side="right", padx=5)
            ctk.CTkButton(box, text="PING", width=50, fg_color=self.colors["matrix"], text_color="#000000", command=lambda dev=d: self.icloud.play_sound(dev)).pack(side="right", padx=5)

    def track_device(self, device):
        self.log_event(f"UPLINKing_TO_DEVICE: {device.display_name.upper()}")
        loc = self.icloud.get_device_location(device)
        if loc:
            lat, lon, acc = loc
            self.map_view.set_position(lat, lon)
            self.map_view.set_marker(lat, lon, text=device.display_name)
            self.map_view.set_zoom(15)
            self.log_event(f"COORDS_LOCKED: {lat}, {lon}")
        else:
            self.log_event("LOCATION_UNAVAILABLE.")

    # Vault Functions
    def vault_store(self):
        lbl = self.vault_lbl_entry.get()
        val = self.vault_val_entry.get()
        if lbl and val:
            self.vault.save_secret(lbl, val)
            self.vault_lbl_entry.delete(0, "end")
            self.vault_val_entry.delete(0, "end")
            self.refresh_vault_display()
            self.log_event(f"VAULT_ENTRY_ENCRYPTED: {lbl}")

    def refresh_vault_display(self):
        for w in self.vault_scroller.winfo_children(): w.destroy()
        for label in self.vault.list_labels():
            box = ctk.CTkFrame(self.vault_scroller, fg_color="#111111", border_width=1, border_color=self.colors["border"])
            box.pack(pady=5, fill="x")
            ctk.CTkLabel(box, text=label, text_color=self.colors["neon_red"]).pack(side="left", padx=15)
            ctk.CTkButton(box, text="DECRYPT", width=80, fg_color="transparent", border_width=1, border_color=self.colors["neon_red"], text_color=self.colors["neon_red"], command=lambda l=label: self.view_secret(l)).pack(side="right", padx=10)

    def view_secret(self, label):
        val = self.vault.get_secret(label)
        self.log_event(f"VAULT_ACCESS [{label}]: {val}")

    def on_shutdown(self):
        self.log_event("OS_SHUTDOWN_SEQUENCE_INITIATED.")
        self.destroy()

if __name__ == "__main__":
    app = NeuralLinkOS()
    app.mainloop()
