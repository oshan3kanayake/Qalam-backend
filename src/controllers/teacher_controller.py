from src.database.local_db import DatabaseManager
import uuid
from datetime import date


class TeacherController:
    @staticmethod
    def get_all_teachers() -> list:
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT teacher_id, registration_number, first_name, last_name, gender, position, phone, status "
            "FROM teacher_profiles ORDER BY created_at DESC"
        )
        teachers = []
        for r in rows:
            teachers.append((
                r['teacher_id'][:8],
                r['registration_number'] or "N/A",
                f"{r['first_name']} {r['last_name']}",
                r['position'] or "Teacher",
                r['gender'] or "Unknown",
                r['phone'] or "No phone",
                r['status'] or "Active",
                r['teacher_id']
            ))
        return teachers

    @staticmethod
    def add_teacher(data: dict) -> bool:
        from src.utils.security import require_permission, hash_password
        require_permission("teachers", "create")
        db = DatabaseManager()
        branch_rec = db.fetchone(
            "SELECT branch_id FROM masjid_branches LIMIT 1")
        branch_id = branch_rec['branch_id'] if branch_rec else str(
            uuid.uuid4())

        names = data.get("name", "New Teacher").split(" ", 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ""

        dob = data.get("dob")
        age = data.get("age")
        if isinstance(age, str) and age.isdigit():
            age = int(age)

        registration_number = data.get(
            "registration_number") or f"T{str(uuid.uuid4())[:6].upper()}"
        join_date = data.get("join_date") or date.today().isoformat()

        teacher_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO teacher_profiles (teacher_id, branch_id, registration_number, first_name, last_name, date_of_birth, age, gender, position, appointment_date, salary, payment_method, bank_account, qualification, specialization, phone, address, emergency_contact, join_date, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                teacher_id,
                branch_id,
                registration_number,
                first_name,
                last_name,
                dob,
                age,
                data.get("gender"),
                data.get("position"),
                data.get("appointment_date"),
                float(data.get("salary") or 0),
                data.get("payment_method"),
                data.get("bank_account"),
                data.get("qualification"),
                data.get("specialization"),
                data.get("phone"),
                data.get("address"),
                data.get("emergency_contact"),
                join_date,
                data.get("status", "Active")
            )
        )

        password = data.get("password") or "teach123"
        hashed_password = hash_password(password)
        db.execute(
            "INSERT INTO users (user_id, branch_id, first_name, last_name, email, password_hash, address, contact_no, registration_number, date_of_birth, gender, join_date, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                teacher_id,
                branch_id,
                first_name,
                last_name,
                data.get("email", ""),
                hashed_password,
                data.get("address", ""),
                data.get("phone", ""),
                registration_number,
                dob,
                data.get("gender"),
                join_date,
                data.get("status", "Active")
            )
        )

        role_rec = db.fetchone(
            "SELECT role_id FROM roles WHERE role_name = ?", ("Teacher",))
        if not role_rec:
            raise ValueError("Role 'Teacher' does not exist in roles database.")
        db.execute("INSERT OR IGNORE INTO user_roles (user_id, role_id) VALUES (?, ?)",
                   (teacher_id, role_rec['role_id']))

        return True

    @staticmethod
    def get_teacher_by_id(teacher_id: str) -> dict:
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        search_id = validate_id_search(teacher_id)
        
        row = db.fetchone(
            "SELECT * FROM teacher_profiles WHERE teacher_id LIKE ?",
            (f"{search_id}%",)
        )
        if not row:
            return {}
            
        user_row = db.fetchone(
            "SELECT email FROM users WHERE user_id LIKE ?",
            (f"{search_id}%",)
        )
        
        data = dict(row)
        if user_row:
            data['email'] = user_row.get('email', '')
            
        return data

    @staticmethod
    def update_teacher(data: dict) -> bool:
        from src.utils.security import require_permission
        require_permission("teachers", "edit")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        teacher_id = validate_id_search(data.get("id"))

        names = data.get("name", "").split(" ", 1)
        first_name = names[0] if names else ""
        last_name = names[1] if len(names) > 1 else ""

        db.execute(
            "UPDATE teacher_profiles SET "
            "registration_number = ?, first_name = ?, last_name = ?, date_of_birth = ?, "
            "gender = ?, position = ?, appointment_date = ?, salary = ?, "
            "payment_method = ?, bank_account = ?, qualification = ?, specialization = ?, "
            "phone = ?, address = ?, emergency_contact = ?, status = ? "
            "WHERE teacher_id LIKE ?",
            (
                data.get("registration_number"),
                first_name,
                last_name,
                data.get("dob"),
                data.get("gender"),
                data.get("position"),
                data.get("appointment_date"),
                float(data.get("salary") or 0),
                data.get("payment_method"),
                data.get("bank_account"),
                data.get("qualification"),
                data.get("specialization"),
                data.get("phone"),
                data.get("address"),
                data.get("emergency_contact"),
                data.get("status"),
                f"{teacher_id}%"
            )
        )

        db.execute(
            "UPDATE users SET first_name = ?, last_name = ?, contact_no = ?, registration_number = ?, email = ? WHERE user_id LIKE ?",
            (
                first_name,
                last_name,
                data.get("phone"),
                data.get("registration_number"),
                data.get("email"),
                f"{teacher_id}%"
            )
        )
        return True
