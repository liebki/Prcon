"""Configuration file management."""

import json
import os


def get_config_path():
    """Return config file path."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "rcon_llm_config.json")


def load_config():
    """Load config data."""
    path = get_config_path()
    if not os.path.exists(path):
        return {}
    
    try:
        with open(path, "r", encoding="utf8") as file:
            return json.load(file)
        
    except Exception:
        return {}


def save_config(data):
    """Save config data."""
    path = get_config_path()
    with open(path, "w", encoding="utf8") as file:
        json.dump(data, file)


def save_selected_model(model):
    """Save selected model."""
    data = load_config()
    data["model"] = model
    save_config(data)


def load_selected_model():
    """Load selected model."""
    data = load_config()
    return data.get("model")
