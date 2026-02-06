import sys
import logging
from pyicloud import PyiCloudService

# Configure logging for professional trace
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(name)s: %(message)s')
logger = logging.getLogger("ICloudManager")

class ICloudManager:
    """
    Manages iCloud connectivity and Find My iPhone features.
    """
    def __init__(self, email, password):
        self.email = email
        self.password = password
        self.api = None
        self.devices = []

    def login(self):
        """
        Attempts to authenticate with iCloud.
        Returns (success, message).
        """
        if not self.email or not self.password:
            return False, "CREDENTIALS_MISSING: Check .env configuration."

        try:
            logger.info(f"Attempting authentication for {self.email}...")
            self.api = PyiCloudService(self.email, self.password)
            return True, "AUTHENTICATION_INITIALIZED"
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False, f"AUTH_ERROR: {str(e)}"

    def requires_2fa(self):
        """Checks if Two-Factor Authentication is required."""
        return self.api is not None and self.api.requires_2fa

    def validate_2fa_code(self, code):
        """Validates the 2FA code provided by the user."""
        try:
            result = self.api.validate_verification_code(code)
            if result:
                logger.info("2FA validation successful.")
                return True, "VALIDATION_SUCCESS"
            return False, "VALIDATION_FAILED: Invalid code."
        except Exception as e:
            return False, f"2FA_ERROR: {str(e)}"

    def get_devices(self):
        """Fetches and refreshes the list of associated devices."""
        if not self.api:
            return []
        try:
            # Re-fetch devices to ensure fresh data
            self.devices = list(self.api.devices.values())
            logger.info(f"Synchronized {len(self.devices)} devices.")
            return self.devices
        except Exception as e:
            logger.error(f"Failed to fetch devices: {e}")
            return []

    def get_device_location(self, device):
        """
        Retrieves the GPS coordinates of a specific device.
        Returns (latitude, longitude, accuracy) or None.
        """
        try:
            location = device.location()
            if location:
                lat = location.get('latitude')
                lon = location.get('longitude')
                acc = location.get('horizontalAccuracy')
                logger.info(f"Location retrieved for {device.display_name}: {lat}, {lon}")
                return lat, lon, acc
            logger.warning(f"No location data available for {device.display_name}")
            return None
        except Exception as e:
            logger.error(f"Location error for {device.display_name}: {e}")
            return None

    def play_sound(self, device):
        """Triggers the 'Play Sound' feature on the device."""
        try:
            device.play_sound()
            logger.info(f"Sound triggered on {device.display_name}")
            return True, "SIGNAL_EMITTED: Device should be chirping."
        except Exception as e:
            return False, f"COMMAND_FAILED: {str(e)}"

    def send_notification(self, device, message, subject="SYSTEM_ALERT"):
        """Sends a notification message to the device."""
        try:
            device.display_message(subject, message)
            logger.info(f"Notification sent to {device.display_name}")
            return True, "PACKET_SENT: Message delivered to device."
        except Exception as e:
            return False, f"COMMAND_FAILED: {str(e)}"

if __name__ == "__main__":
    # Test block
    print("ICloudManager Module Ready.")
