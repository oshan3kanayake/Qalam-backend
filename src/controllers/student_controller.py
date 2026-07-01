from src.database.local_db import DatabaseManager
import uuid
from datetime import date


class StudentController:
    @staticmethod
    def get_all_students() -> list:
        """
        Fetches all students from the SQLite database.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT s.student_id, s.first_name, s.last_name, s.age, s.gender, s.parent_guardian, s.parent_phone, "
            "c.class_name, s.quran_progress, s.hifz_progress, s.attendance_pct "
            "FROM students s "
            "LEFT JOIN classes c ON s.class_id = c.class_id "
            "ORDER BY s.enrollment_date DESC"
        )

        students = []
        for r in rows:
            students.append((
                r['student_id'][:8],
                f"{r['first_name']} {r['last_name']}",
                str(r['age'] or "N/A"),
                r['class_name'] or "Unassigned",
                "—",
                r['hifz_progress'] or 0,
                r['attendance_pct'] or 0,
                r['student_id']
            ))
        return students

    @staticmethod
    def get_student_by_id(student_id: str) -> dict | None:
        db = DatabaseManager()
        row = db.fetchone(
            "SELECT s.student_id, s.first_name, s.last_name, s.date_of_birth, s.age, s.gender, "
            "s.parent_guardian, s.parent_phone, s.family_id, c.class_name, s.quran_progress, "
            "s.hifz_progress, s.attendance_pct, s.special_needs, s.current_juz_number, "
            "s.juz_start_date, s.juz_completion_date, s.memorization_percentage, s.tajweed_level, "
            "s.arabic_reading_level, s.islamic_studies_topic, s.special_achievements, s.teacher_notes, "
            "s.hifz_checkbox_data "
            "FROM students s "
            "LEFT JOIN classes c ON s.class_id = c.class_id "
            "WHERE s.student_id = ?", (student_id,)
        )
        if not row:
            return None
            
        data = dict(row)
        return {
            "id": data["student_id"],
            "name": f"{data['first_name']} {data['last_name']}".strip(),
            "dob": data["date_of_birth"],
            "gender": data["gender"],
            "family_id": data["family_id"],
            "parent": data["parent_guardian"],
            "contact": data["parent_phone"],
            "class": data["class_name"] or "Select...",
            "quran_progress": data["quran_progress"],
            "hifz_progress": data["hifz_progress"],
            "special_needs": data["special_needs"],
            "current_juz_number": data["current_juz_number"],
            "juz_start_date": data["juz_start_date"],
            "juz_completion_date": data["juz_completion_date"],
            "memorization_percentage": data["memorization_percentage"],
            "tajweed_level": data["tajweed_level"],
            "arabic_reading_level": data["arabic_reading_level"],
            "islamic_studies_topic": data["islamic_studies_topic"],
            "special_achievements": data["special_achievements"],
            "teacher_notes": data["teacher_notes"],
            "hifz_checkbox_data": data.get("hifz_checkbox_data")
        }

    @staticmethod
    def update_student(data: dict) -> bool:
        """
        Updates an existing student in the SQLite database with validation.
        """
        from src.utils.security import require_permission
        require_permission("students", "edit")
        db = DatabaseManager()

        from src.utils.validators import validate_id_search
        raw_id = validate_id_search(data.get('id'))
        student_id = f"{raw_id}%"

        # Backend validations
        if "name" in data:
            name_val = data.get("name", "").strip()
            if not name_val:
                raise ValueError("Student name cannot be empty.")

        if "dob" in data and data.get("dob"):
            dob_str = data.get("dob")
            try:
                dob_val = date.fromisoformat(dob_str)
                if dob_val > date.today():
                    raise ValueError("Date of birth cannot be in the future.")
            except ValueError as ve:
                if "future" in str(ve):
                    raise ve
                raise ValueError("Invalid date format for date of birth.")

        if "gender" in data:
            gender_val = data.get("gender")
            if gender_val == "Select..." or not gender_val:
                raise ValueError("Gender must be specified.")

        if "parent" in data:
            parent_val = data.get("parent", "").strip()
            if not parent_val:
                raise ValueError("Parent/Guardian name cannot be empty.")

        if "contact" in data:
            contact_val = data.get("contact", "").strip()
            if not contact_val:
                raise ValueError("Parent contact phone cannot be empty.")

        if "family_id" in data:
            family_id = data.get("family_id", "").strip()
            if family_id:
                # check database integrity
                fam_exists = db.fetchone("SELECT household_id FROM households WHERE household_id = ?", (family_id,))
                if not fam_exists:
                    raise ValueError(f"Family ID '{family_id}' does not exist in households database.")
            
        columns = []
        params = []

        if name_value := data.get("name"):
            names = name_value.split(" ", 1)
            columns.extend(["first_name = ?", "last_name = ?"])
            params.extend([names[0], names[1] if len(names) > 1 else ""])

        if "dob" in data and data.get("dob"):
            dob_str = data.get("dob")
            age = None
            try:
                dob = date.fromisoformat(dob_str)
                age = date.today().year - dob.year
            except ValueError:
                age = None
            columns.append("date_of_birth = ?")
            params.append(dob_str)
            columns.append("age = ?")
            params.append(age)

        if "gender" in data:
            columns.append("gender = ?")
            params.append(data.get("gender"))

        if "family_id" in data:
            family_id = data.get("family_id", "").strip()
            columns.append("family_id = ?")
            params.append(family_id if family_id else None)

        if "parent" in data:
            columns.append("parent_guardian = ?")
            params.append(data.get("parent"))

        if "contact" in data:
            columns.append("parent_phone = ?")
            params.append(data.get("contact"))

        if "class" in data:
            class_name = data.get("class")
            if class_name == "Select...":
                class_id = None
            else:
                class_rec = db.fetchone(
                    "SELECT class_id FROM classes WHERE class_name = ?", (class_name,))
                class_id = class_rec['class_id'] if class_rec else None
            columns.append("class_id = ?")
            params.append(class_id)

        if "quran_progress" in data:
            columns.append("quran_progress = ?")
            params.append(data.get("quran_progress"))

        if "hifz_progress" in data:
            columns.append("hifz_progress = ?")
            params.append(int(data.get("hifz_progress") or 0))

        if "special_needs" in data:
            columns.append("special_needs = ?")
            params.append(data.get("special_needs"))
            
        new_fields = [
            "current_juz_number", "juz_start_date", "juz_completion_date", 
            "memorization_percentage", "tajweed_level", "arabic_reading_level",
            "islamic_studies_topic", "special_achievements", "teacher_notes"
        ]
        for field in new_fields:
            if field in data:
                columns.append(f"{field} = ?")
                params.append(data.get(field))

        if not columns:
            return False

        params.append(student_id)
        query = f"UPDATE students SET {', '.join(columns)} WHERE student_id LIKE ?"
        try:
            db.execute(query, tuple(params))
            return True
        except Exception as e:
            raise RuntimeError(f"Database error updating student: {e}")

    @staticmethod
    def add_student(data: dict) -> bool:
        """
        Inserts a new student into the SQLite database with validation.
        """
        from src.utils.security import require_permission
        require_permission("students", "create")
        db = DatabaseManager()

        # Backend validations
        name_val = data.get("name", "").strip()
        if not name_val or name_val == "New Student":
            raise ValueError("Student full name is required.")

        dob_str = data.get("dob")
        if not dob_str:
            raise ValueError("Date of birth is required.")
        try:
            dob_val = date.fromisoformat(dob_str)
            if dob_val > date.today():
                raise ValueError("Date of birth cannot be in the future.")
        except ValueError as ve:
            if "future" in str(ve):
                raise ve
            raise ValueError("Invalid date of birth format.")

        gender_val = data.get("gender")
        if not gender_val or gender_val == "Select...":
            raise ValueError("Student gender is required.")

        parent_val = data.get("parent", "").strip()
        if not parent_val:
            raise ValueError("Parent/Guardian name is required.")

        contact_val = data.get("contact", "").strip()
        if not contact_val:
            raise ValueError("Parent contact phone number is required.")

        class_name = data.get("class")
        if not class_name or class_name == "Select...":
            raise ValueError("Assigned class is required.")

        level_val = data.get("level")
        if not level_val or level_val == "Select...":
            raise ValueError("Academic level is required.")

        family_id = data.get("family_id", "").strip()
        if family_id:
            fam_exists = db.fetchone("SELECT household_id FROM households WHERE household_id = ?", (family_id,))
            if not fam_exists:
                raise ValueError(f"Family ID '{family_id}' does not exist in households database.")
        else:
            family_id = None

        branch_rec = db.fetchone(
            "SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_rec['branch_id'] if branch_rec else str(uuid.uuid4())

        names = name_val.split(" ", 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ""

        age = date.today().year - dob_val.year

        class_rec = db.fetchone(
            "SELECT class_id FROM classes WHERE class_name = ?", (class_name,))
        if not class_rec:
            raise ValueError(f"Class '{class_name}' does not exist in classes database.")
        class_id = class_rec['class_id']

        sid = f"S{str(uuid.uuid4())[:6].upper()}"

        try:
            db.execute(
                "INSERT INTO students (student_id, branch_id, first_name, last_name, date_of_birth, age, gender, family_id, parent_guardian, parent_phone, class_id, quran_progress, hifz_progress, attendance_pct, special_needs, current_juz_number, juz_start_date, juz_completion_date, memorization_percentage, tajweed_level, arabic_reading_level, islamic_studies_topic, special_achievements, teacher_notes, enrollment_date) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    sid,
                    branch,
                    first_name,
                    last_name,
                    dob_str,
                    age,
                    gender_val,
                    family_id,
                    parent_val,
                    contact_val,
                    class_id,
                    data.get("quran_progress"),
                    int(data.get("hifz_progress") or 0),
                    100,
                    data.get("special_needs"),
                    data.get("current_juz_number"),
                    data.get("juz_start_date"),
                    data.get("juz_completion_date"),
                    data.get("memorization_percentage"),
                    data.get("tajweed_level"),
                    data.get("arabic_reading_level"),
                    data.get("islamic_studies_topic"),
                    data.get("special_achievements"),
                    data.get("teacher_notes"),
                    date.today().isoformat()
                )
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Database error enrolling student: {e}")

    @staticmethod
    def update_hifz_progress(student_id: str, checkbox_data: str, hifz_pct: int) -> bool:
        """
        Updates the hifz checkbox data and hifz progress percentage for a student.
        student_id: the short ID prefix (e.g. 'S001')
        checkbox_data: comma-separated string of 0/1 values for 114 surahs
        hifz_pct: integer percentage (0-100)
        """
        from src.utils.security import require_permission
        require_permission("students", "edit")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        raw_id = validate_id_search(student_id)
        sid = f"{raw_id}%"

        try:
            db.execute(
                "UPDATE students SET hifz_checkbox_data = ?, hifz_progress = ? WHERE student_id LIKE ?",
                (checkbox_data, hifz_pct, sid)
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Database error updating hifz progress: {e}")
