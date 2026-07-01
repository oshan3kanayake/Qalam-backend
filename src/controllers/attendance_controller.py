from src.database.local_db import DatabaseManager
import uuid
from datetime import datetime


class AttendanceController:
    STATUS_OPTIONS = ["Present", "Absent", "Late", "Excused", "Holiday"]

    @staticmethod
    def get_classes() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT class_id, class_name FROM classes ORDER BY class_name")

    @staticmethod
    def get_students_for_class(class_id: str) -> list:
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT student_id, first_name, last_name, class_id FROM students WHERE class_id = ? ORDER BY first_name, last_name",
            (class_id,)
        )
        students = []
        for r in rows:
            students.append({
                "student_id": r["student_id"],
                "name": f"{r['first_name']} {r['last_name']}",
                "class_id": r["class_id"],
                "status": "Present",
                "notes": ""
            })
        return students

    @staticmethod
    def get_attendance_for_date(class_id: str, attendance_date: str) -> dict:
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT student_id, status, check_in_time, notes FROM attendance_records "
            "WHERE class_id = ? AND attendance_date = ?",
            (class_id, attendance_date)
        )
        return {row['student_id']: row for row in rows}

    @staticmethod
    def save_attendance(class_id: str, attendance_date: str, teacher_id: str, recorded_by: str, attendance_data: list[dict]) -> bool:
        db = DatabaseManager()
        if not class_id or not attendance_date:
            raise ValueError("Class ID and Attendance Date are required fields.")

        if not teacher_id or not teacher_id.strip():
            raise ValueError("Teacher ID is required to save attendance.")

        teacher_id = teacher_id.strip()
        recorded_by = recorded_by.strip() if recorded_by else None

        # Validate that class exists
        class_exists = db.fetchone("SELECT class_id FROM classes WHERE class_id = ?", (class_id,))
        if not class_exists:
            raise ValueError(f"Class ID '{class_id}' does not exist in classes database.")

        # Validate that teacher exists
        teacher_exists = db.fetchone("SELECT user_id FROM users WHERE user_id = ?", (teacher_id,))
        if not teacher_exists:
            raise ValueError(f"Teacher ID '{teacher_id}' does not exist in users database.")

        branch_row = db.fetchone(
            "SELECT branch_id FROM masjid_branches LIMIT 1")
        branch_id = branch_row['branch_id'] if branch_row else str(
            uuid.uuid4())

        try:
            for record in attendance_data:
                student_id = record.get('student_id')
                status = record.get('status', 'Present')
                notes = record.get('notes', '')
                check_in_time = record.get('check_in_time', datetime.now().strftime('%H:%M'))

                if not student_id:
                    raise ValueError("Student ID is required for each record.")

                student_exists = db.fetchone("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
                if not student_exists:
                    raise ValueError(f"Student ID '{student_id}' does not exist in students database.")

                existing = db.fetchone(
                    "SELECT attendance_id FROM attendance_records "
                    "WHERE student_id = ? AND attendance_date = ? AND class_id = ?",
                    (student_id, attendance_date, class_id)
                )
                if existing:
                    db.execute(
                        "UPDATE attendance_records SET status = ?, check_in_time = ?, notes = ?, teacher_id = ?, recorded_by = ?, recorded_at = ? "
                        "WHERE attendance_id = ?",
                        (status, check_in_time, notes, teacher_id, recorded_by,
                         datetime.now().isoformat(), existing['attendance_id'])
                    )
                else:
                    db.execute(
                        "INSERT INTO attendance_records (attendance_id, branch_id, student_id, class_id, teacher_id, attendance_date, status, check_in_time, notes, recorded_by, recorded_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (str(uuid.uuid4()), branch_id, student_id, class_id, teacher_id,
                         attendance_date, status, check_in_time, notes, recorded_by, datetime.now().isoformat())
                    )
            return True
        except ValueError as ve:
            raise ve
        except Exception as e:
            raise RuntimeError(f"Database error while saving attendance: {e}")

    @staticmethod
    def get_weekly_attendance(class_id: str, dates: list[str]) -> dict:
        db = DatabaseManager()
        if not dates: return {}
        
        placeholders = ','.join(['?'] * len(dates))
        query = f"""
            SELECT student_id, attendance_date, status 
            FROM attendance_records 
            WHERE class_id = ? AND attendance_date IN ({placeholders})
        """
        rows = db.fetchall(query, (class_id, *dates))
        
        # map: { student_id: { date1: status, date2: status } }
        result = {}
        for r in rows:
            sid = r['student_id']
            if sid not in result:
                result[sid] = {}
            result[sid][r['attendance_date']] = r['status']
        return result

    @staticmethod
    def save_weekly_attendance(class_id: str, teacher_id: str, recorded_by: str, attendance_data: list[dict]) -> bool:
        db = DatabaseManager()
        if not class_id:
            raise ValueError("Class ID is required.")

        if not teacher_id or not teacher_id.strip():
            raise ValueError("Teacher ID is required to save attendance.")

        teacher_id = teacher_id.strip()
        recorded_by = recorded_by.strip() if recorded_by else None

        # Validate that class exists
        class_exists = db.fetchone("SELECT class_id FROM classes WHERE class_id = ?", (class_id,))
        if not class_exists:
            raise ValueError(f"Class ID '{class_id}' does not exist in classes database.")

        # Validate that teacher exists
        teacher_exists = db.fetchone("SELECT user_id FROM users WHERE user_id = ?", (teacher_id,))
        if not teacher_exists:
            raise ValueError(f"Teacher ID '{teacher_id}' does not exist in users database.")

        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch_id = branch_row['branch_id'] if branch_row else str(uuid.uuid4())

        try:
            for record in attendance_data:
                student_id = record.get('student_id')
                attendance_date = record.get('date')
                status = record.get('status') # 'Present' or 'Absent'

                if not student_id or not attendance_date or not status:
                    raise ValueError("Student ID, date, and status are required for each record.")

                student_exists = db.fetchone("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
                if not student_exists:
                    raise ValueError(f"Student ID '{student_id}' does not exist in students database.")

                existing = db.fetchone(
                    "SELECT attendance_id FROM attendance_records "
                    "WHERE student_id = ? AND attendance_date = ? AND class_id = ?",
                    (student_id, attendance_date, class_id)
                )
                if existing:
                    db.execute(
                        "UPDATE attendance_records SET status = ?, teacher_id = ?, recorded_by = ?, recorded_at = ? "
                        "WHERE attendance_id = ?",
                        (status, teacher_id, recorded_by, datetime.now().isoformat(), existing['attendance_id'])
                    )
                else:
                    db.execute(
                        "INSERT INTO attendance_records (attendance_id, branch_id, student_id, class_id, teacher_id, attendance_date, status, recorded_by, recorded_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (str(uuid.uuid4()), branch_id, student_id, class_id, teacher_id,
                         attendance_date, status, recorded_by, datetime.now().isoformat())
                    )
            return True
        except ValueError as ve:
            raise ve
        except Exception as e:
            raise RuntimeError(f"Database error while saving weekly attendance: {e}")

