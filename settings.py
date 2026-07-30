import os
import json

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "file_html": "inputs/schedule.html",
    "choices_path": "inputs/choices.txt",
    "saves_dir": "saves",
    "theme": "catppuccin-macchiato",
}


def load_settings():
    """
    Membaca file settings.json jika ada, atau mengembalikan dan membuat settings.json default jika belum ada.
    """
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return dict(DEFAULT_SETTINGS)

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Merge with default settings to handle missing keys
        config = dict(DEFAULT_SETTINGS)
        if isinstance(data, dict):
            config.update(data)
        return config
    except Exception:
        return dict(DEFAULT_SETTINGS)


def save_settings(config):
    """
    Menyimpan konfigurasi saat ini ke file settings.json.
    """
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[!] Gagal menyimpan {SETTINGS_FILE}: {e}")
