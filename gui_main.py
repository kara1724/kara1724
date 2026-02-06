import customtkinter as ctk
import os
import datetime
import threading
import random
import psutil
import webbrowser
import folium
from dotenv import load_dotenv
from icloud_manager import ICloudManager
from ai_engine import AIEngine
from vault_manager import VaultManager

# Load environment variables
load_dotenv()

class HackerAssistantGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NEURAL_LINK_OS v2.0 - SECURE_TERMINAL")
        self.geometry("1200x800")

        # Cyberpunk Palette
        self.colors = {
            "bg": "#050505",
            "sidebar_bg": "#0a0a0a",
            "panel_bg": "#0f0f0f",
            "matrix_green": "#00FF41",
            "amber": "#FFB000",
            "cyan": "#00F3FF",
            "red": "#FF003C",
            "border": "#1a1a1a"
        }

        # Components
        self.icloud = ICloudManager(os.getenv("ICLOUD_EMAIL"), os.getenv("ICLOUD_PASSWORD"))
        self.ai = AIEngine()
        self.vault = VaultManager()

        self.setup_layout()
        self.start_fake_logs()
        self.update_system_stats()
        self.log_message("SYSTEM_BOOT_SEQUENCE_COMPLETE. ENCRYPTION_ACTIVE.")

    def setup_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. SIDEBAR (Vertical Iconic Menu)
        self.sidebar = ctk.CTkFrame(self, width=100, corner_radius=0, fg_color=self.colors["sidebar_bg"], border_width=1, border_color=self.colors["border"])
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.logo = ctk.CTkLabel(self.sidebar, text="[NL]", font=ctk.CTkFont(family="Courier", size=24, weight="bold"), text_color=self.colors["matrix_green"])
        self.logo.pack(pady=30)

        # Navigation Buttons (using emojis as icons for now)
        self.create_nav_btn("🤖\nAI", "ai")
        self.create_nav_btn("📱\niCLD", "icloud")
        self.create_nav_btn("⚙️\nSYS", "system")
        self.create_nav_btn("🔐\nVLT", "vault")
        self.create_nav_btn("🛠️\nCFG", "settings")

        # 2. MAIN CONTAINER
        self.main_container = ctk.CTkFrame(self, fg_color=self.colors["bg"], corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        self.frames = {}
        self.setup_ai_frame()
        self.setup_icloud_frame()
        self.setup_system_frame()
        self.setup_vault_frame()
        self.setup_settings_frame()

        self.show_frame("ai")

        # 3. LOG PANEL (Bottom)
        self.bottom_panel = ctk.CTkFrame(self, height=150, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["border"])
        self.bottom_panel.grid(row=1, column=1, sticky="ew", padx=5, pady=(0, 5))

        self.log_display = ctk.CTkTextbox(self.bottom_panel, height=140, fg_color="transparent", text_color=self.colors["matrix_green"], font=ctk.CTkFont(family="Consolas", size=12))
        self.log_display.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_display.configure(state="disabled")

    def create_nav_btn(self, text, frame_name):
        btn = ctk.CTkButton(self.sidebar, text=text, width=80, height=80, fg_color="transparent", border_width=1, border_color=self.colors["border"], text_color=self.colors["matrix_green"], hover_color="#1a1a1a", font=ctk.CTkFont(size=14), command=lambda: self.show_frame(frame_name))
        btn.pack(pady=10, padx=10)

    # --- FRAME SETUP METHODS ---

    def setup_ai_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["ai"] = frame

        # Chat Header
        header = ctk.CTkLabel(frame, text="NEURAL_LINK // AI_INTERFACE", font=ctk.CTkFont(family="Courier", size=16, weight="bold"), text_color=self.colors["cyan"])
        header.pack(pady=(10, 0))

        self.chat_box = ctk.CTkTextbox(frame, fg_color="#080808", text_color=self.colors["matrix_green"], font=ctk.CTkFont(family="Consolas", size=14), border_width=1, border_color=self.colors["border"])
        self.chat_box.pack(pady=10, padx=10, fill="both", expand=True)
        self.chat_box.configure(state="disabled")

        # Input Area
        input_row = ctk.CTkFrame(frame, fg_color="transparent")
        input_row.pack(fill="x", side="bottom", pady=10, padx=10)

        self.voice_btn = ctk.CTkButton(input_row, text="🎤", width=50, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["cyan"], command=self.run_voice)
        self.voice_btn.pack(side="left", padx=(0, 10))

        self.chat_input = ctk.CTkEntry(input_row, placeholder_text="COMMAND_INPUT >", fg_color="#000000", border_color=self.colors["matrix_green"], text_color=self.colors["matrix_green"], font=ctk.CTkFont(family="Consolas"))
        self.chat_input.pack(side="left", fill="x", expand=True)
        self.chat_input.bind("<Return>", lambda e: self.send_chat())

        self.run_btn = ctk.CTkButton(input_row, text="EXEC", width=80, fg_color=self.colors["matrix_green"], text_color="#000000", font=ctk.CTkFont(weight="bold"), command=self.send_chat)
        self.run_btn.pack(side="right", padx=(10, 0))

    def setup_icloud_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["icloud"] = frame

        # Split into Device List and Digital Map Grid
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        # Device List
        list_pane = ctk.CTkFrame(frame, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["border"])
        list_pane.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(list_pane, text="ACTIVE_DEVICES", text_color=self.colors["amber"], font=ctk.CTkFont(weight="bold")).pack(pady=10)

        self.dev_scroll = ctk.CTkScrollableFrame(list_pane, fg_color="transparent")
        self.dev_scroll.pack(fill="both", expand=True, padx=5, pady=5)

        self.conn_btn = ctk.CTkButton(list_pane, text="INIT_CLOUD_LINK", command=self.icloud_connect, fg_color="transparent", border_width=1, border_color=self.colors["amber"], text_color=self.colors["amber"])
        self.conn_btn.pack(pady=10, padx=10, fill="x")

        # Digital Map Grid
        self.map_pane = ctk.CTkFrame(frame, fg_color="#000000", border_width=1, border_color=self.colors["cyan"])
        self.map_pane.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        self.map_canvas = ctk.CTkCanvas(self.map_pane, bg="#000000", highlightthickness=0)
        self.map_canvas.pack(fill="both", expand=True)
        self.draw_grid()

        self.coord_lbl = ctk.CTkLabel(self.map_pane, text="GPS: NULL", font=ctk.CTkFont(family="Courier", size=12), text_color=self.colors["cyan"])
        self.coord_lbl.pack(pady=5)

    def draw_grid(self):
        # Draw a hacker-style grid on the canvas
        self.map_canvas.delete("all")
        w, h = 600, 600 # approximate
        step = 40
        for i in range(0, 1000, step):
            self.map_canvas.create_line(i, 0, i, 1000, fill="#003B00", width=1)
            self.map_canvas.create_line(0, i, 1000, i, fill="#003B00", width=1)
        self.map_canvas.create_text(300, 300, text="SCANNING...", fill=self.colors["cyan"], font=("Courier", 20))

    def setup_system_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["system"] = frame

        ctk.CTkLabel(frame, text="CORE_SYSTEM_TELEMETRY", font=ctk.CTkFont(family="Courier", size=20, weight="bold"), text_color=self.colors["matrix_green"]).pack(pady=20)

        stats_box = ctk.CTkFrame(frame, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["border"])
        stats_box.pack(pady=10, padx=50, fill="x")

        self.cpu_lbl = self.create_stat_row(stats_box, "CPU_LOAD:")
        self.ram_lbl = self.create_stat_row(stats_box, "MEM_USAGE:")
        self.disk_lbl = self.create_stat_row(stats_box, "DISK_I/O:")
        self.proc_lbl = self.create_stat_row(stats_box, "PROCESS_COUNT:")

        # Process list preview
        self.proc_box = ctk.CTkTextbox(frame, height=200, fg_color="#050505", border_width=1, border_color=self.colors["border"], text_color=self.colors["matrix_green"], font=("Consolas", 12))
        self.proc_box.pack(pady=20, padx=50, fill="both", expand=True)

    def create_stat_row(self, parent, label):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(row, text=label, text_color=self.colors["matrix_green"], width=150, anchor="w").pack(side="left")
        val = ctk.CTkLabel(row, text="0%", text_color=self.colors["cyan"], font=ctk.CTkFont(weight="bold"))
        val.pack(side="left")
        return val

    def setup_vault_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["vault"] = frame

        ctk.CTkLabel(frame, text="ENCRYPTED_VAULT_STORAGE", font=ctk.CTkFont(family="Courier", size=20, weight="bold"), text_color=self.colors["red"]).pack(pady=20)

        input_pane = ctk.CTkFrame(frame, fg_color=self.colors["panel_bg"], border_width=1, border_color=self.colors["red"])
        input_pane.pack(pady=10, padx=50, fill="x")

        self.v_label = ctk.CTkEntry(input_pane, placeholder_text="SECRET_LABEL", fg_color="#000000", border_color=self.colors["red"])
        self.v_label.grid(row=0, column=0, padx=10, pady=10)
        self.v_value = ctk.CTkEntry(input_pane, placeholder_text="SECRET_VALUE", show="*", fg_color="#000000", border_color=self.colors["red"])
        self.v_value.grid(row=0, column=1, padx=10, pady=10)

        ctk.CTkButton(input_pane, text="LOCK_DATA", fg_color=self.colors["red"], text_color="#000000", command=self.save_to_vault).grid(row=0, column=2, padx=10, pady=10)

        self.v_scroll = ctk.CTkScrollableFrame(frame, fg_color="#050505", border_width=1, border_color=self.colors["border"])
        self.v_scroll.pack(pady=20, padx=50, fill="both", expand=True)
        self.refresh_vault_list()

    def setup_settings_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["settings"] = frame
        ctk.CTkLabel(frame, text="NEURAL_OS_CONFIGURATION", font=ctk.CTkFont(family="Courier", size=20, weight="bold"), text_color=self.colors["amber"]).pack(pady=20)

        # Basic settings
        self.ai_model_sel = ctk.CTkOptionMenu(frame, values=["llama3.1", "llama3.1:8b"], fg_color=self.colors["panel_bg"], button_color=self.colors["amber"], button_hover_color="#885500")
        self.ai_model_sel.pack(pady=10)

        ctk.CTkButton(frame, text="PURGE_HISTORY", command=lambda: setattr(self.ai, 'history', []), fg_color=self.colors["red"]).pack(pady=10)

    # --- LOGIC METHODS ---

    def show_frame(self, name):
        for frame in self.frames.values():
            frame.pack_forget()
            frame.grid_forget()

        if name == "icloud":
            self.frames[name].pack(fill="both", expand=True)
        elif name == "system":
            self.frames[name].pack(fill="both", expand=True)
        else:
            self.frames[name].pack(fill="both", expand=True)

    def log_message(self, msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_display.configure(state="normal")
        self.log_display.insert("end", f"[{ts}] {msg}\n")
        self.log_display.see("end")
        self.log_display.configure(state="disabled")

    def start_fake_logs(self):
        fake_msgs = ["ENCRYPTING_UDP_STREAM...", "SCANNING_EXT_NETWORK...", "BYPASSING_XSS_PROTECTION...", "DUMPING_HASH_TABLES...", "PROXY_ROTATION_SUCCESS", "SQL_INJECTION_TEST_RUNNING..."]
        def run():
            while True:
                import time
                time.sleep(random.randint(4, 12))
                self.after(0, lambda: self.log_message(random.choice(fake_msgs)))
        threading.Thread(target=run, daemon=True).start()

    def update_system_stats(self):
        def run():
            while True:
                cpu = psutil.cpu_percent()
                ram = psutil.virtual_memory().percent
                procs = len(psutil.pids())

                # Top 5 processes
                p_text = "PID\tNAME\t\tCPU%\n"
                try:
                    for p in sorted(psutil.process_iter(['pid', 'name', 'cpu_percent']), key=lambda x: x.info['cpu_percent'], reverse=True)[:5]:
                        p_text += f"{p.info['pid']}\t{p.info['name'][:15]}\t\t{p.info['cpu_percent']}%\n"
                except: pass

                self.after(0, lambda c=cpu, r=ram, p=procs, pt=p_text: self.refresh_stats_ui(c, r, p, pt))
                import time
                time.sleep(2)
        threading.Thread(target=run, daemon=True).start()

    def refresh_stats_ui(self, cpu, ram, procs, pt):
        self.cpu_lbl.configure(text=f"{cpu}%")
        self.ram_lbl.configure(text=f"{ram}%")
        self.proc_lbl.configure(text=str(procs))
        self.proc_box.configure(state="normal")
        self.proc_box.delete("1.0", "end")
        self.proc_box.insert("1.0", pt)
        self.proc_box.configure(state="disabled")

    def send_chat(self):
        prompt = self.chat_input.get()
        if not prompt: return
        self.chat_input.delete(0, "end")

        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"USER > {prompt}\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")

        self.log_message(f"AI_QUERY_INIT: {prompt[:20]}...")

        def process():
            response = self.ai.chat(prompt)
            self.after(0, lambda: self.display_ai_reply(response))
        threading.Thread(target=process).start()

    def display_ai_reply(self, reply):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"NEURAL_LINK > {reply}\n\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")
        self.ai.speak(reply)
        self.log_message("AI_RESPONSE_RECEIVED")

    def run_voice(self):
        self.log_message("VOICE_READY...")
        def record():
            text = self.ai.listen()
            if text:
                self.after(0, lambda: self.chat_input.insert(0, text))
            else:
                self.after(0, lambda: self.log_message("VOICE_TIMEOUT"))
        threading.Thread(target=record).start()

    def icloud_connect(self):
        self.log_message("ESTABLISHING_ICLOUD_HANDSHAKE...")
        success, msg = self.icloud.login()
        if success:
            if self.icloud.requires_2fa():
                self.show_2fa()
            else:
                self.refresh_devices()
        else:
            self.log_message(f"ICLOUD_ERROR: {msg}")

    def show_2fa(self):
        dialog = ctk.CTkInputDialog(text="Enter 2FA Code:", title="SECURE_AUTH")
        code = dialog.get_input()
        if code:
            if self.icloud.validate_2fa_code(code)[0]:
                self.refresh_devices()
            else:
                self.log_message("2FA_INVALID")

    def refresh_devices(self):
        for w in self.dev_scroll.winfo_children(): w.destroy()
        devices = self.icloud.get_devices()
        for d in devices:
            f = ctk.CTkFrame(self.dev_scroll, fg_color="#1a1a1a")
            f.pack(pady=2, fill="x")
            ctk.CTkLabel(f, text=d.display_name, text_color=self.colors["matrix_green"]).pack(side="left", padx=10)
            ctk.CTkButton(f, text="LOC", width=40, fg_color=self.colors["cyan"], text_color="#000000", command=lambda dev=d: self.map_device(dev)).pack(side="right", padx=5)
            ctk.CTkButton(f, text="PING", width=40, command=lambda dev=d: self.icloud.play_sound(dev)).pack(side="right", padx=5)

    def map_device(self, device):
        loc = self.icloud.get_device_location(device)
        if loc:
            lat, lon, acc = loc
            self.coord_lbl.configure(text=f"GPS: {lat}, {lon} (ACC: {acc}m)")
            self.draw_target_on_grid(lat, lon)

            # Optionally open real map
            m = folium.Map(location=[lat, lon], zoom_start=15)
            folium.Marker([lat, lon], popup=device.display_name).add_to(m)
            m.save("map.html")
            webbrowser.open("file://" + os.path.realpath("map.html"))
        else:
            self.log_message("LOC_UNAVAILABLE")

    def draw_target_on_grid(self, lat, lon):
        self.map_canvas.delete("target")
        # Fake mapping coords to grid pixels for visual effect
        x = random.randint(100, 500)
        y = random.randint(100, 500)
        self.map_canvas.create_oval(x-10, y-10, x+10, y+10, outline=self.colors["red"], width=2, tags="target")
        self.map_canvas.create_line(x-20, y, x+20, y, fill=self.colors["red"], tags="target")
        self.map_canvas.create_line(x, y-20, x, y+20, fill=self.colors["red"], tags="target")

    def save_to_vault(self):
        l, v = self.v_label.get(), self.v_value.get()
        if l and v:
            self.vault.save_secret(l, v)
            self.v_label.delete(0, "end")
            self.v_value.delete(0, "end")
            self.refresh_vault_list()
            self.log_message(f"DATA_LOCKED: {l}")

    def refresh_vault_list(self):
        for w in self.v_scroll.winfo_children(): w.destroy()
        for label in self.vault.list_labels():
            f = ctk.CTkFrame(self.v_scroll, fg_color="#1a1a1a")
            f.pack(pady=2, fill="x")
            ctk.CTkLabel(f, text=label, text_color=self.colors["red"]).pack(side="left", padx=10)
            ctk.CTkButton(f, text="VIEW", width=40, command=lambda lbl=label: self.view_vault_item(lbl)).pack(side="right", padx=5)

    def view_vault_item(self, label):
        val = self.vault.get_secret(label)
        self.log_message(f"VAULT_DECRYPT [{label}]: {val}")

if __name__ == "__main__":
    app = HackerAssistantGUI()
    try:
        app.mainloop()
    except Exception as e:
        print(f"TERMINAL_CRASH: {e}")
