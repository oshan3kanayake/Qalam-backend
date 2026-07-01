import uuid
from src.database.local_db import DatabaseManager

class JumuahController:
    @staticmethod
    def add_record(data: dict) -> str:
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        record_id = str(uuid.uuid4())
        
        db.execute(
            "INSERT INTO jumuah_records (record_id, branch_id, date, imam_name, khutbah_topic, "
            "khutbah_summary, khutbah_language, first_azan_time, khutbah_start_time, "
            "iqamah_time, prayer_end_time, attendance_count, notes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                record_id, branch, data.get("date"), data.get("imam_name"), 
                data.get("khutbah_topic"), data.get("khutbah_summary"),
                data.get("khutbah_language"), data.get("first_azan_time"),
                data.get("khutbah_start_time"), data.get("iqamah_time"),
                data.get("prayer_end_time"), data.get("attendance_count", 0),
                data.get("notes")
            )
        )
        return record_id

    @staticmethod
    def update_record(record_id: str, data: dict):
        db = DatabaseManager()
        db.execute(
            "UPDATE jumuah_records SET date=?, imam_name=?, khutbah_topic=?, "
            "khutbah_summary=?, khutbah_language=?, first_azan_time=?, "
            "khutbah_start_time=?, iqamah_time=?, prayer_end_time=?, "
            "attendance_count=?, notes=? WHERE record_id=?",
            (
                data.get("date"), data.get("imam_name"), data.get("khutbah_topic"),
                data.get("khutbah_summary"), data.get("khutbah_language"),
                data.get("first_azan_time"), data.get("khutbah_start_time"),
                data.get("iqamah_time"), data.get("prayer_end_time"),
                data.get("attendance_count", 0), data.get("notes"), record_id
            )
        )

    @staticmethod
    def get_all_records() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM jumuah_records ORDER BY date DESC")

    @staticmethod
    def delete_record(record_id: str):
        db = DatabaseManager()
        db.execute("DELETE FROM jumuah_records WHERE record_id=?", (record_id,))

    @staticmethod
    def get_imam_names() -> list:
        # Imams from existing teachers/staff
        db = DatabaseManager()
        rows = db.fetchall("SELECT first_name, last_name FROM teacher_profiles")
        # Also include anyone from users with 'Imam' role
        imam_role_users = db.fetchall(
            "SELECT u.first_name, u.last_name FROM users u "
            "JOIN user_roles ur ON u.user_id = ur.user_id "
            "JOIN roles r ON ur.role_id = r.role_id "
            "WHERE r.role_name = 'Imam'"
        )
        names = set()
        for r in rows + imam_role_users:
            name = f"{r['first_name']} {r['last_name']}".strip()
            if name:
                names.add(name)
        return sorted(list(names))
