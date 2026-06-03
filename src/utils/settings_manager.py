import json
import os
import sys
from pathlib import Path
from src.utils.config import ACCENT_COLOR

APP_NAME_FOLDER = "jderuai"

def get_settings_path():
    """Returns the platform-standard path for the settings file."""
    home = Path.home()
    if sys.platform == "win32":
        # Windows: %APPDATA%\jderuai\settings.json
        base_path = Path(os.environ.get("APPDATA", home / "AppData/Roaming"))
    elif sys.platform == "darwin":
        # macOS: ~/Library/Application Support/jderuai/settings.json
        base_path = home / "Library/Application Support"
    else:
        # Linux/Unix: ~/.config/jderuai/settings.json (XDG standard)
        base_path = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config"))
    
    config_dir = base_path / APP_NAME_FOLDER
    config_dir.mkdir(parents=True, exist_ok=True)
    target_path = config_dir / "settings.json"
    
    # Migration: Move local settings.json if it exists and system one doesn't
    local_path = Path("settings.json")
    if local_path.exists() and not target_path.exists():
        try:
            import shutil
            shutil.move(str(local_path), str(target_path))
        except Exception:
            pass
            
    return target_path

SETTINGS_FILE = get_settings_path()

DEFAULT_SETTINGS = {
    "appearance_mode": "Dark",
    "ui_scaling": "100%",
    "accent_color": ACCENT_COLOR,
    "performance_mode": False,
    "verbose_logging": False,
    "news_enabled": True,
    "node_size": 100,
    "edge_width": 2,
    "completion_sound": True,
    "language": "English"
}

class SettingsManager:
    @staticmethod
    def load():
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    return {**DEFAULT_SETTINGS, **json.load(f)}
            except Exception:
                return DEFAULT_SETTINGS.copy()
        return DEFAULT_SETTINGS.copy()

    @staticmethod
    def save(settings):
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(settings, f, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")
