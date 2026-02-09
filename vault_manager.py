from cryptography.fernet import Fernet
import os
import json

class VaultManager:
    def __init__(self, key_file="vault.key", vault_file="vault.json"):
        self.key_file = key_file
        self.vault_file = vault_file
        self.key = self._load_or_generate_key()
        self.fernet = Fernet(self.key)

    def _load_or_generate_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            return key

    def save_secret(self, label, secret):
        data = self._load_vault()
        encrypted_secret = self.fernet.encrypt(secret.encode()).decode()
        data[label] = encrypted_secret
        self._save_vault(data)

    def get_secret(self, label):
        data = self._load_vault()
        encrypted_secret = data.get(label)
        if encrypted_secret:
            return self.fernet.decrypt(encrypted_secret.encode()).decode()
        return None

    def _load_vault(self):
        if os.path.exists(self.vault_file):
            try:
                with open(self.vault_file, "r") as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_vault(self, data):
        with open(self.vault_file, "w") as f:
            json.dump(data, f)

    def list_labels(self):
        return list(self._load_vault().keys())

if __name__ == "__main__":
    vault = VaultManager()
    vault.save_secret("test_key", "top_secret_value")
    print(f"Stored: test_key")
    print(f"Retrieved: {vault.get_secret('test_key')}")
