"""
event_controller.py
MMMS - Masjid Mahalla Management System
Controller for Islamic events and sub-task management.
"""

import uuid
from src.database.local_db import DatabaseManager


class EventController:
    @staticmethod
    def add_event(name, date_greg, date_hijri, time, location,
                  budget=0, status="Planning", description="", created_by=""):
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        eid = str(uuid.uuid4())
        db.execute(
            "INSERT INTO islamic_events (event_id, branch_id, event_name, "
            "event_date_gregorian, event_date_hijri, event_time, location, "
            "budget, status, description, created_by) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (eid, branch, name, date_greg, date_hijri, time,
             location, budget, status, description, created_by))
        return eid

    @staticmethod
    def update_event(event_id, **kwargs):
        db = DatabaseManager()
        allowed = ["event_name", "event_date_gregorian", "event_date_hijri",
                    "event_time", "location", "budget", "status", "description"]
        sets = []
        vals = []
        for k, v in kwargs.items():
            if k in allowed:
                sets.append(f"{k}=?")
                vals.append(v)
        if sets:
            vals.append(event_id)
            db.execute(f"UPDATE islamic_events SET {','.join(sets)} WHERE event_id=?", tuple(vals))

    @staticmethod
    def get_events(status_filter=None):
        db = DatabaseManager()
        if status_filter:
            from src.utils.validators import validate_search_query
            status_filter = validate_search_query(status_filter)
            if status_filter != "All":
                return db.fetchall(
                    "SELECT * FROM islamic_events WHERE status=? ORDER BY event_date_gregorian DESC",
                    (status_filter,))
        return db.fetchall("SELECT * FROM islamic_events ORDER BY event_date_gregorian DESC")

    @staticmethod
    def delete_event(event_id):
        db = DatabaseManager()
        db.execute("DELETE FROM event_tasks WHERE event_id = ?", (event_id,))
        db.execute("DELETE FROM islamic_events WHERE event_id = ?", (event_id,))

    @staticmethod
    def add_task(event_id, task_name, assigned_to="", due_date="",
                 priority="Medium", notes=""):
        db = DatabaseManager()
        
        if not event_id or not event_id.strip():
            raise ValueError("Event ID is required.")
        event_id = event_id.strip()
        event_exists = db.fetchone("SELECT event_id FROM islamic_events WHERE event_id = ?", (event_id,))
        if not event_exists:
            raise ValueError(f"Event ID '{event_id}' does not exist in islamic_events database.")

        tid = str(uuid.uuid4())
        db.execute(
            "INSERT INTO event_tasks (task_id, event_id, task_name, assigned_to, "
            "due_date, priority, notes) VALUES (?,?,?,?,?,?,?)",
            (tid, event_id, task_name, assigned_to, due_date, priority, notes))
        return tid

    @staticmethod
    def update_task(task_id, status):
        db = DatabaseManager()
        db.execute("UPDATE event_tasks SET status=? WHERE task_id=?", (status, task_id))

    @staticmethod
    def get_tasks_for_event(event_id):
        db = DatabaseManager()
        return db.fetchall(
            "SELECT * FROM event_tasks WHERE event_id=? ORDER BY priority DESC, due_date ASC",
            (event_id,))

    @staticmethod
    def delete_task(task_id):
        db = DatabaseManager()
        db.execute("DELETE FROM event_tasks WHERE task_id = ?", (task_id,))
