from src.database.local_db import DatabaseManager
import uuid

class ClassController:
    @staticmethod
    def get_classes() -> list:
        db = DatabaseManager()
        return db.fetchall(
            "SELECT c.*, t.first_name, t.last_name "
            "FROM classes c "
            "LEFT JOIN users t ON c.teacher_id = t.user_id "
            "ORDER BY c.class_name"
        )

    @staticmethod
    def get_class_names() -> list:
        """Returns a list of class name strings for populating combo boxes."""
        db = DatabaseManager()
        rows = db.fetchall("SELECT class_name FROM classes ORDER BY class_name")
        return [r['class_name'] for r in rows]

    @staticmethod
    def add_class(class_name: str, teacher_id: str = None) -> str:
        """
        Creates a new class in the database.
        Returns the new class_id.
        Raises ValueError if name is empty or already exists.
        """
        db = DatabaseManager()
        class_name = class_name.strip()
        if not class_name:
            raise ValueError("Class name cannot be empty.")

        existing = db.fetchone(
            "SELECT class_id FROM classes WHERE class_name = ?", (class_name,))
        if existing:
            raise ValueError(f"A class named '{class_name}' already exists.")

        if teacher_id:
            teacher_exists = db.fetchone("SELECT user_id FROM users WHERE user_id = ?", (teacher_id,))
            if not teacher_exists:
                raise ValueError("Selected teacher does not exist.")

        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch_id = branch_row['branch_id'] if branch_row else str(uuid.uuid4())

        class_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO classes (class_id, branch_id, class_name, teacher_id) VALUES (?, ?, ?, ?)",
            (class_id, branch_id, class_name, teacher_id)
        )
        return class_id

    @staticmethod
    def assign_students_to_class(class_id: str, student_ids: list) -> bool:
        """
        Assigns the given student IDs to the specified class.
        Students not in the list who were previously in this class are unassigned.
        """
        db = DatabaseManager()
        if not class_id:
            raise ValueError("Class ID is required.")

        # First, unassign all students currently in this class
        db.execute(
            "UPDATE students SET class_id = NULL WHERE class_id = ?",
            (class_id,)
        )

        # Then assign selected students
        for sid in student_ids:
            db.execute(
                "UPDATE students SET class_id = ? WHERE student_id = ?",
                (class_id, sid)
            )
        return True

    @staticmethod
    def get_all_students_brief() -> list:
        """
        Returns all students with their ID, name, and current class_id
        for use in the assign-students dialog.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT s.student_id, s.first_name, s.last_name, s.class_id, c.class_name "
            "FROM students s "
            "LEFT JOIN classes c ON s.class_id = c.class_id "
            "ORDER BY s.first_name, s.last_name"
        )
        return [
            {
                "student_id": r["student_id"],
                "name": f"{r['first_name']} {r['last_name']}",
                "class_id": r["class_id"],
                "class_name": r["class_name"] or "Unassigned"
            }
            for r in rows
        ]


