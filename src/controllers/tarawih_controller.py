import uuid
from src.database.local_db import DatabaseManager

class TarawihController:
    @staticmethod
    def add_record(data: dict) -> str:
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        record_id = str(uuid.uuid4())
        
        db.execute(
            "INSERT INTO tarawih_records (record_id, branch_id, date, night_number, "
            "total_attendees, men_count, women_count, children_count, juz_recited, "
            "imam_name, duration_minutes, weather, notes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                record_id, branch, data.get("date"), data.get("night_number"),
                data.get("total_attendees", 0), data.get("men_count", 0),
                data.get("women_count", 0), data.get("children_count", 0),
                data.get("juz_recited"), data.get("imam_name"),
                data.get("duration_minutes", 0), data.get("weather"), data.get("notes")
            )
        )
        return record_id

    @staticmethod
    def update_record(record_id: str, data: dict):
        db = DatabaseManager()
        db.execute(
            "UPDATE tarawih_records SET date=?, night_number=?, total_attendees=?, "
            "men_count=?, women_count=?, children_count=?, juz_recited=?, "
            "imam_name=?, duration_minutes=?, weather=?, notes=? WHERE record_id=?",
            (
                data.get("date"), data.get("night_number"), data.get("total_attendees", 0),
                data.get("men_count", 0), data.get("women_count", 0),
                data.get("children_count", 0), data.get("juz_recited"),
                data.get("imam_name"), data.get("duration_minutes", 0),
                data.get("weather"), data.get("notes"), record_id
            )
        )

    @staticmethod
    def get_records_by_year(year: str) -> list:
        from src.utils.validators import validate_search_query
        year = validate_search_query(year)
        if not year.isdigit() or len(year) != 4:
            raise ValueError("Year must be a 4-digit number.")
        db = DatabaseManager()
        # Assume year is YYYY
        return db.fetchall("SELECT * FROM tarawih_records WHERE date LIKE ? ORDER BY night_number ASC", (f"{year}%",))

    @staticmethod
    def get_all_records() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM tarawih_records ORDER BY date DESC")

    @staticmethod
    def delete_record(record_id: str):
        db = DatabaseManager()
        db.execute("DELETE FROM tarawih_records WHERE record_id=?", (record_id,))

    @staticmethod
    def get_summary_stats(year: str) -> dict:
        records = TarawihController.get_records_by_year(year)
        if not records:
            return {"average": 0, "total": 0, "peak": 0}
        
        total = sum(r['total_attendees'] for r in records)
        average = total // len(records)
        peak = max(r['total_attendees'] for r in records)
        
        return {
            "average": average,
            "total": total,
            "peak": peak
        }
