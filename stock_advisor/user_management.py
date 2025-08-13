import json
import os

class UserProfileManager:
    def __init__(self, storage_path="user_profiles.json"):
        self.storage_path = storage_path
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, "w") as f:
                json.dump({}, f)

    def load_profiles(self):
        with open(self.storage_path, "r") as f:
            return json.load(f)

    def save_profiles(self, profiles):
        with open(self.storage_path, "w") as f:
            json.dump(profiles, f, indent=2)

    def add_or_update_user(self, user_id, profile_data):
        profiles = self.load_profiles()
        profiles[user_id] = profile_data
        self.save_profiles(profiles)

    def get_user_profile(self, user_id):
        profiles = self.load_profiles()
        return profiles.get(user_id)

if __name__ == "__main__":
    manager = UserProfileManager()
    user_id = "user123"
    profile = {
        "risk_tolerance": "medium",
        "investment_goal": "earn $1000 weekly",
        "notification_email": "user@example.com",
        "preferred_symbols": ["AAPL", "MSFT", "SPY"]
    }
    manager.add_or_update_user(user_id, profile)
    print(manager.get_user_profile(user_id))