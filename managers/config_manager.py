import json
import os

class ConfigManager:
    def __init__(self, defaults_file="sheetbox_defaults.json", saved_file="saved_configs.json"):
        self.defaults_file = defaults_file
        self.saved_file = saved_file

    def save_defaults(self, config):
        """Save current configuration as specific defaults file."""
        try:
            with open(self.defaults_file, "w") as f:
                json.dump(config, f)
            return True
        except Exception as e:
            print(f"Error saving defaults: {e}")
            return False

    def load_defaults(self):
        """Load defaults from file."""
        if os.path.exists(self.defaults_file):
            try:
                with open(self.defaults_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading defaults: {e}")
        return {}

    def get_saved_configs(self):
        """Return list of saved configurations."""
        if not os.path.exists(self.saved_file):
            return []
        try:
            with open(self.saved_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading saved configs: {e}")
            return []

    def save_new_config(self, config, name):
        """Append a new configuration to the saved list."""
        config['name'] = name.strip()
        saved = self.get_saved_configs()
        saved.append(config)
        try:
            with open(self.saved_file, "w") as f:
                json.dump(saved, f)
            return True
        except Exception as e:
            print(f"Error saving new config: {e}")
            return False

    def delete_config(self, index):
        """Delete configuration at index."""
        saved = self.get_saved_configs()
        if 0 <= index < len(saved):
            del saved[index]
            try:
                with open(self.saved_file, "w") as f:
                    json.dump(saved, f)
                return True
            except Exception as e:
                print(f"Error deleting config: {e}")
        return False

    def toggle_favorite(self, index):
        """Toggle favorite status of configuration at index."""
        saved = self.get_saved_configs()
        if 0 <= index < len(saved):
            saved[index]['is_favorite'] = not saved[index].get('is_favorite', False)
            try:
                with open(self.saved_file, "w") as f:
                    json.dump(saved, f)
                return True
            except Exception as e:
                print(f"Error toggling favorite: {e}")
        return False

    def factory_reset(self):
        """Remove defaults file."""
        if os.path.exists(self.defaults_file):
            try:
                os.remove(self.defaults_file)
                return True
            except Exception as e:
                print(f"Error resetting defaults: {e}")
                return False
        return True
