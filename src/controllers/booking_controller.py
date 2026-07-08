"""booking_controller.py — CRUD controller for the Facility Bookings module."""
import uuid
from src.database.local_db import DatabaseManager


class BookingController:
    @staticmethod
    def get_all_bookings() -> list:
        db = DatabaseManager()
        return db.fetchall(
            "SELECT booking_id, facility, requester_name, requester_contact, "
            "booking_date, start_time, end_time, purpose, attendees, status, notes "
            "FROM facility_bookings ORDER BY booking_date DESC, start_time ASC"
        )

    @staticmethod
    def get_booking_by_id(booking_id: str) -> dict:
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        bid = validate_id_search(booking_id)
        row = db.fetchone("SELECT * FROM facility_bookings WHERE booking_id = ?", (bid,))
        return row or {}

    @staticmethod
    def add_booking(data: dict) -> str:
        from src.utils.security import require_permission
        require_permission("calendar", "create")
        db = DatabaseManager()
        facility = (data.get("facility") or "").strip()
        if not facility:
            raise ValueError("Facility is required.")
        requester = (data.get("requester_name") or "").strip()
        if not requester:
            raise ValueError("Requester name is required.")
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        try:
            attendees = int(data.get("attendees") or 0)
        except (ValueError, TypeError):
            attendees = 0
        bid = str(uuid.uuid4())
        try:
            db.execute(
                "INSERT INTO facility_bookings (booking_id, branch_id, facility, "
                "requester_name, requester_contact, booking_date, start_time, end_time, "
                "purpose, attendees, status, notes) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (bid, branch, facility, requester, data.get("requester_contact", ""),
                 data.get("booking_date", ""), data.get("start_time", ""), data.get("end_time", ""),
                 data.get("purpose", ""), attendees, data.get("status", "Pending"), data.get("notes", ""))
            )
        except Exception as e:
            raise RuntimeError(f"Database error adding booking: {e}")
        return bid

    @staticmethod
    def update_booking(data: dict) -> bool:
        from src.utils.security import require_permission
        require_permission("calendar", "edit")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        bid = validate_id_search(data.get("id"))
        allowed = ["facility", "requester_name", "requester_contact", "booking_date",
                   "start_time", "end_time", "purpose", "attendees", "status", "notes"]
        columns, params = [], []
        for field in allowed:
            if field in data:
                columns.append(f"{field} = ?")
                if field == "attendees":
                    try:
                        params.append(int(data.get(field) or 0))
                    except (ValueError, TypeError):
                        params.append(0)
                else:
                    params.append(data.get(field))
        if not columns:
            return False
        params.append(bid)
        query = f"UPDATE facility_bookings SET {', '.join(columns)} WHERE booking_id = ?"
        try:
            db.execute(query, tuple(params)); return True
        except Exception as e:
            raise RuntimeError(f"Database error updating booking: {e}")

    @staticmethod
    def delete_booking(booking_id: str) -> bool:
        from src.utils.security import require_permission
        require_permission("calendar", "delete")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        bid = validate_id_search(booking_id)
        try:
            db.execute("DELETE FROM facility_bookings WHERE booking_id = ?", (bid,)); return True
        except Exception as e:
            raise RuntimeError(f"Database error deleting booking: {e}")
