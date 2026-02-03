"""API key management using OS keyring."""

import time

try:
    import keyring
except Exception:
    keyring = None

from util.config_manager import load_config, save_config

APP_NAME = "prcon_mc_client"
KEY_NAME = "llm_api_key"

def is_keyring_available():
    """Return True if keyring is available."""
    return keyring is not None


def save_api_key(api_key):
    """Save api key to OS keyring and update metadata."""
    if not is_keyring_available():
        print("Keyring not available. Install 'keyring' to save the api key.")
        return False

    try:
        assert keyring is not None
        keyring.set_password(APP_NAME, KEY_NAME, api_key)

        data = load_config()
        data["has_keyring_key"] = True

        data["api_key_saved"] = int(time.time())
        data.pop("api_key", None)

        save_config(data)
        return True
    except Exception as exc:
        print(f"Failed to save api key: {exc}")
        return False


def load_api_key():
    """Load api key from OS keyring if not expired."""
    data = load_config()
    saved = data.get("api_key_saved")

    has_key = data.get("has_keyring_key")
    if not saved or not has_key:
        return None

    now = int(time.time())
    if now - int(saved) > 30 * 24 * 60 * 60:
        return None

    if not is_keyring_available():
        return None

    try:
        assert keyring is not None
        return keyring.get_password(APP_NAME, KEY_NAME)
    except Exception:
        return None


def get_api_key_status():
    """Return api key status and days remaining."""
    data = load_config()
    saved = data.get("api_key_saved")

    has_key = data.get("has_keyring_key")
    if not saved or not has_key:
        return "missing", 0

    if not is_keyring_available():
        return "missing", 0

    now = int(time.time())
    age = now - int(saved)

    max_age = 30 * 24 * 60 * 60
    if age > max_age:
        return "expired", 0

    remaining = max_age - age
    days = max(0, int(remaining / (24 * 60 * 60)))

    return "valid", days
