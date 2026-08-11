import os
import json

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "html_files": [
        "inputs/kelas-internal.html",
        "inputs/kelas-bersama.html",
        "inputs/kelas-eksternal.html",
    ],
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

        # Handle backward compatibility / migration for file_html
        if "html_files" not in data:
            if "file_html" in data:
                if isinstance(data["file_html"], list):
                    config["html_files"] = data["file_html"]
                elif isinstance(data["file_html"], str):
                    config["html_files"] = [data["file_html"]]

        # Ensure html_files is a list
        if isinstance(config.get("html_files"), str):
            config["html_files"] = [config["html_files"]]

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
