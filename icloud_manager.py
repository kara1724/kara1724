import sys
from pyicloud import PyiCloudService
import logging

class ICloudManager:
    def __init__(self, email, password):
        self.email = email
        self.password = password
        self.api = None
        self.devices = []
        self.logger = logging.getLogger("ICloudManager")

    def login(self):
        if not self.email or not self.password:
            return False, "Credentials missing in config"
        try:
            self.api = PyiCloudService(self.email, self.password)
            return True, "Login successful"
        except Exception as e:
            return False, str(e)

    def requires_2fa(self):
        if self.api is None:
            return False
        return self.api.requires_2fa

    def send_2fa_code(self):
        if not self.api.send_verification_code():
            return False, "Failed to send verification code"
        return True, "Verification code sent"

    def validate_2fa_code(self, code):
        if not self.api.validate_verification_code(code):
            return False, "Invalid verification code"
        return True, "2FA validated"

    def get_devices(self):
        if not self.api:
            return []
        self.devices = self.api.devices
        return self.devices

    def find_device_by_name(self, name):
        for device in self.get_devices():
            if name.lower() in device.display_name.lower():
                return device
        return None

    def get_device_location(self, device):
        # Returns (latitude, longitude, accuracy)
        location = device.location()
        if location:
            return location.get('latitude'), location.get('longitude'), location.get('horizontalAccuracy')
        return None

    def play_sound(self, device):
        try:
            device.play_sound()
            return True, f"Sound triggered on {device.display_name}"
        except Exception as e:
            return False, str(e)

    def display_message(self, device, message, subject='Hacker Assistant'):
        try:
            device.display_message(subject, message)
            return True, f"Message sent to {device.display_name}"
        except Exception as e:
            return False, str(e)

if __name__ == "__main__":
    # Basic testing stub
    import os
    from dotenv import load_dotenv
    load_dotenv()

    email = os.getenv("ICLOUD_EMAIL")
    password = os.getenv("ICLOUD_PASSWORD")

    if email and password:
        manager = ICloudManager(email, password)
        success, msg = manager.login()
        print(msg)
        if manager.requires_2fa():
            print("2FA required. Please run via GUI or implement CLI input.")
    else:
        print("Credentials not found in .env")
