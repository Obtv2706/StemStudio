import json
import os
from datetime import datetime
from config import HISTORY_FILE, MAX_HISTORY_FILES


class HistoryManager:
    def __init__(self):
        self.history_path = HISTORY_FILE
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.history_path):
            try:
                with open(self.history_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "recent_files": [],
            "recent_output_folders": [],
            "custom_presets": [],
            "window_geometry": {},
            "last_settings": {}
        }

    def _save(self):
        os.makedirs(os.path.dirname(self.history_path), exist_ok=True)
        with open(self.history_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def add_recent_file(self, file_path, model="", device=""):
        entry = {
            "path": file_path,
            "last_opened": datetime.now().isoformat(),
            "model": model,
            "device": device
        }
        
        existing = [f for f in self.data["recent_files"] if f["path"] != file_path]
        existing.insert(0, entry)
        self.data["recent_files"] = existing[:MAX_HISTORY_FILES]
        self._save()

    def add_recent_output_folder(self, folder_path):
        existing = [f for f in self.data["recent_output_folders"] if f != folder_path]
        existing.insert(0, folder_path)
        self.data["recent_output_folders"] = existing[:MAX_HISTORY_FILES]
        self._save()

    def add_custom_preset(self, name, volumes):
        preset = {"name": name, "volumes": volumes}
        existing = [p for p in self.data["custom_presets"] if p["name"] != name]
        existing.append(preset)
        self.data["custom_presets"] = existing
        self._save()

    def get_custom_presets(self):
        return self.data.get("custom_presets", [])

    def get_recent_files(self):
        return self.data.get("recent_files", [])

    def get_recent_output_folders(self):
        return self.data.get("recent_output_folders", [])

    def save_window_geometry(self, width, height, maximized=False):
        self.data["window_geometry"] = {
            "width": width,
            "height": height,
            "maximized": maximized
        }
        self._save()

    def get_window_geometry(self):
        return self.data.get("window_geometry", {})

    def save_last_settings(self, settings):
        self.data["last_settings"] = settings
        self._save()

    def get_last_settings(self):
        return self.data.get("last_settings", {})
