import uuid
from typing import Dict, List
from src.database.local_db import DatabaseManager

class SettingsController:
    @staticmethod
    def get_setting(key: str, default: str = "") -> str:
        db = DatabaseManager()
        row = db.fetchone("SELECT setting_value FROM settings WHERE setting_key = ?", (key,))
        return row['setting_value'] if row else default

    @staticmethod
    def set_setting(key: str, value: str):
        db = DatabaseManager()
        # UPSERT logic using SQLite
        db.execute(
            "INSERT INTO settings (setting_key, setting_value) VALUES (?, ?) "
            "ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value",
            (key, value)
        )

    @staticmethod
    def get_all_settings() -> Dict[str, str]:
        db = DatabaseManager()
        rows = db.fetchall("SELECT setting_key, setting_value FROM settings")
        return {r['setting_key']: r['setting_value'] for r in rows}

    @staticmethod
    def get_all_users() -> List[Dict]:
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT u.user_id, u.first_name, u.last_name, u.email, u.status, r.role_name "
            "FROM users u "
            "JOIN user_roles ur ON u.user_id = ur.user_id "
            "JOIN roles r ON ur.role_id = r.role_id "
            "ORDER BY u.created_at DESC"
        )
        return rows

    @staticmethod
    def create_user(first_name: str, last_name: str, email: str, role_name: str, password: str):
        from src.utils.security import hash_password, require_permission
        require_permission("settings", "create")
        db = DatabaseManager()
        role = db.fetchone("SELECT role_id FROM roles WHERE role_name = ?", (role_name,))
        if not role: raise ValueError("Invalid role.")
        hashed = hash_password(password)
        uid = str(uuid.uuid4())
        db.execute(
            "INSERT INTO users (user_id, branch_id, first_name, last_name, email, password_hash, status) "
            "VALUES (?, (SELECT branch_id FROM branches LIMIT 1), ?, ?, ?, ?, 'Active')",
            (uid, first_name, last_name, email, hashed)
        )
        db.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)", (uid, role["role_id"]))

    @staticmethod
    def update_user(user_id: str, first_name: str, last_name: str, email: str, role_name: str, password: str = None):
        from src.utils.security import hash_password, require_permission
        require_permission("settings", "edit")
        db = DatabaseManager()
        role = db.fetchone("SELECT role_id FROM roles WHERE role_name = ?", (role_name,))
        if not role: raise ValueError("Invalid role.")
        
        if password:
            hashed = hash_password(password)
            db.execute(
                "UPDATE users SET first_name = ?, last_name = ?, email = ?, password_hash = ? WHERE user_id = ?",
                (first_name, last_name, email, hashed, user_id)
            )
        else:
            db.execute(
                "UPDATE users SET first_name = ?, last_name = ?, email = ? WHERE user_id = ?",
                (first_name, last_name, email, user_id)
            )
            
        db.execute("UPDATE user_roles SET role_id = ? WHERE user_id = ?", (role["role_id"], user_id))

    @staticmethod
    def reset_user_password(user_id: str, new_password: str):
        from src.utils.security import hash_password, require_permission
        require_permission("settings", "edit")
        db = DatabaseManager()
        hashed = hash_password(new_password)
        db.execute("UPDATE users SET password_hash = ? WHERE user_id = ?", (hashed, user_id))

    @staticmethod
    def update_user_status(user_id: str, status: str):
        db = DatabaseManager()
        db.execute("UPDATE users SET status = ? WHERE user_id = ?", (status, user_id))

    @staticmethod
    def delete_user(user_id: str):
        db = DatabaseManager()
        db.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
        
    @staticmethod
    def backup_database(destination_path: str):
        import shutil
        import os
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "Qalam.db")
        shutil.copy2(db_path, destination_path)

    @staticmethod
    def clear_prayer_cache():
        db = DatabaseManager()
        db.execute("DELETE FROM prayer_time_cache")
