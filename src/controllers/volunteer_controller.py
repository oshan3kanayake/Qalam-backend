"""volunteer_controller.py — CRUD controller for the Volunteers module."""
import uuid
from datetime import date
from src.database.local_db import DatabaseManager


class VolunteerController:
    @staticmethod
    def get_all_volunteers() -> list:
        db = DatabaseManager()
        return db.fetchall(
            "SELECT volunteer_id, name, phone, email, role, skills, availability, "
            "status, notes, joined_date FROM volunteers ORDER BY created_at DESC"
        )

    @staticmethod
    def get_volunteer_by_id(volunteer_id: str) -> dict:
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        vid = validate_id_search(volunteer_id)
        row = db.fetchone("SELECT * FROM volunteers WHERE volunteer_id = ?", (vid,))
        return row or {}

    @staticmethod
    def add_volunteer(data: dict) -> str:
        from src.utils.security import require_permission
        require_permission("members", "create")
        db = DatabaseManager()
        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("Volunteer name is required.")
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        vid = str(uuid.uuid4())
        joined = data.get("joined_date") or date.today().isoformat()
        try:
            db.execute(
                "INSERT INTO volunteers (volunteer_id, branch_id, name, phone, email, "
                "role, skills, availability, status, notes, joined_date) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (vid, branch, name, data.get("phone", ""), data.get("email", ""),
                 data.get("role", ""), data.get("skills", ""), data.get("availability", ""),
                 data.get("status", "Active"), data.get("notes", ""), joined)
            )
        except Exception as e:
            raise RuntimeError(f"Database error adding volunteer: {e}")
        return vid

    @staticmethod
    def update_volunteer(data: dict) -> bool:
        from src.utils.security import require_permission
        require_permission("members", "edit")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        vid = validate_id_search(data.get("id"))
        allowed = ["name", "phone", "email", "role", "skills",
                   "availability", "status", "notes", "joined_date"]
        columns, params = [], []
        for field in allowed:
            if field in data:
                columns.append(f"{field} = ?"); params.append(data.get(field))
        if not columns:
            return False
        params.append(vid)
        query = f"UPDATE volunteers SET {', '.join(columns)} WHERE volunteer_id = ?"
        try:
            db.execute(query, tuple(params)); return True
        except Exception as e:
            raise RuntimeError(f"Database error updating volunteer: {e}")

    @staticmethod
    def delete_volunteer(volunteer_id: str) -> bool:
        from src.utils.security import require_permission
        require_permission("members", "delete")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        vid = validate_id_search(volunteer_id)
        try:
            db.execute("DELETE FROM volunteers WHERE volunteer_id = ?", (vid,)); return True
        except Exception as e:
            raise RuntimeError(f"Database error deleting volunteer: {e}")
