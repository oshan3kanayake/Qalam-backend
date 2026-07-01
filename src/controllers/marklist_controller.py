from src.database.local_db import DatabaseManager
import uuid
from datetime import date


class MarklistController:
    @staticmethod
    def get_all_marklists() -> list:
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT marklist_id, title, item_type, distribution_type, target_group, quantity_per_target, start_date, end_date, notes FROM marklists ORDER BY created_at DESC"
        )
        marklists = []
        for r in rows:
            marklists.append((
                r['marklist_id'][:8],
                r['title'],
                r['item_type'] or "Item",
                r['distribution_type'] or "Per Family",
                r['target_group'] or "Families",
                str(r['quantity_per_target'] or 0),
                r['start_date'] or "-",
                r['end_date'] or "-",
                r['notes'] or ""
            ))
        return marklists

    @staticmethod
    def add_marklist(data: dict) -> bool:
        db = DatabaseManager()
        branch_rec = db.fetchone(
            "SELECT branch_id FROM masjid_branches LIMIT 1")
        branch_id = branch_rec['branch_id'] if branch_rec else str(
            uuid.uuid4())
        marklist_id = str(uuid.uuid4())

        db.execute(
            "INSERT INTO marklists (marklist_id, branch_id, title, description, item_type, distribution_type, target_group, quantity_per_target, start_date, end_date, notes, created_by) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                marklist_id,
                branch_id,
                data.get("title", "Untitled"),
                data.get("description", ""),
                data.get("item_type", "Custom"),
                data.get("distribution_type", "Per Family"),
                data.get("target_group", "All"),
                int(data.get("quantity_per_target") or 0),
                data.get("start_date"),
                data.get("end_date"),
                data.get("notes", ""),
                data.get("created_by", "system")
            )
        )
        return True

    @staticmethod
    def update_marklist(marklist_id: str, data: dict) -> bool:
        db = DatabaseManager()
        db.execute(
            "UPDATE marklists SET title = ?, description = ?, item_type = ?, distribution_type = ?, target_group = ?, quantity_per_target = ?, start_date = ?, end_date = ?, notes = ? WHERE marklist_id = ?",
            (
                data.get("title", "Untitled"),
                data.get("description", ""),
                data.get("item_type", "Custom"),
                data.get("distribution_type", "Per Family"),
                data.get("target_group", "All"),
                int(data.get("quantity_per_target") or 0),
                data.get("start_date"),
                data.get("end_date"),
                data.get("notes", ""),
                marklist_id
            )
        )
        return True

    @staticmethod
    def get_marklist_by_id(marklist_id: str) -> dict:
        db = DatabaseManager()
        return db.fetchone("SELECT * FROM marklists WHERE marklist_id = ?", (marklist_id,))

    @staticmethod
    def get_distribution_summary(marklist_id: str) -> dict:
        db = DatabaseManager()
        total = db.fetchone(
            "SELECT COUNT(*) AS total FROM marklist_records WHERE marklist_id = ?", (marklist_id,))
        received = db.fetchone(
            "SELECT COUNT(*) AS received FROM marklist_records WHERE marklist_id = ? AND status = 'Received'", (marklist_id,))
        return {
            "total": total['total'] if total else 0,
            "received": received['received'] if received else 0,
            "remaining": (total['total'] - received['received']) if total and received else 0
        }

    @staticmethod
    def get_distribution_targets(marklist_id: str, dist_type: str) -> list:
        db = DatabaseManager()
        if dist_type == "Per Family":
            # For each household, check if they have a record in marklist_records
            rows = db.fetchall(
                "SELECT h.household_id, h.household_name, h.member_count, h.address, h.phone, h.area, "
                "COALESCE(m.status, 'Pending') as status, m.received_at, m.received_by "
                "FROM households h "
                "LEFT JOIN marklist_records m ON h.household_id = m.target_id AND m.marklist_id = ? "
                "WHERE h.status = 'Active' "
                "ORDER BY h.household_name",
                (marklist_id,)
            )
            return rows
        return []

    @staticmethod
    def mark_targets_received(marklist_id: str, target_ids: list, distributor: str) -> bool:
        from datetime import datetime
        db = DatabaseManager()
        
        if not marklist_id or not marklist_id.strip():
            raise ValueError("Marklist ID is required.")
        marklist_id = marklist_id.strip()
        marklist_exists = db.fetchone("SELECT marklist_id FROM marklists WHERE marklist_id = ?", (marklist_id,))
        if not marklist_exists:
            raise ValueError(f"Marklist ID '{marklist_id}' does not exist in marklists database.")

        for tid in target_ids:
            if not tid or not tid.strip():
                raise ValueError("Target ID is required.")
            tid = tid.strip()
            household_exists = db.fetchone("SELECT household_id FROM households WHERE household_id = ?", (tid,))
            if not household_exists:
                raise ValueError(f"Household ID '{tid}' does not exist in households database.")
            
            record_id = str(uuid.uuid4())
            now = datetime.now().isoformat()
            existing = db.fetchone("SELECT record_id FROM marklist_records WHERE marklist_id = ? AND target_id = ?", (marklist_id, tid))
            if existing:
                db.execute("UPDATE marklist_records SET status = 'Received', received_at = ?, received_by = ? WHERE record_id = ?", (now, distributor, existing['record_id']))
            else:
                db.execute("INSERT INTO marklist_records (record_id, marklist_id, target_id, target_type, status, received_at, received_by) VALUES (?, ?, ?, ?, ?, ?, ?)", (record_id, marklist_id, tid, "Family", "Received", now, distributor))
        return True
