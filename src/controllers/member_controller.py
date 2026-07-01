from src.database.local_db import DatabaseManager

class MemberController:
    @staticmethod
    def get_all_members() -> list:
        """
        Fetches all users from the SQLite database.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT u.user_id, u.first_name, u.last_name, u.contact_no, r.role_name "
            "FROM users u "
            "JOIN user_roles ur ON u.user_id = ur.user_id "
            "JOIN roles r ON ur.role_id = r.role_id "
            "ORDER BY u.created_at DESC"
        )
        
        members = []
        for i, r in enumerate(rows):
            role_no = f"M-{str(i + 1).zfill(3)}"
            members.append((
                role_no, 
                f"{r['first_name']} {r['last_name']}",
                "F-000", # Static family ID since no households ported yet
                r['contact_no'] or "No phone", 
                "Active", 
                "#10b981", # SUCCESS color string
                r['role_name'],
                r['user_id']
            ))
        return members

    @staticmethod
    def add_member(data: dict) -> bool:
        """
        Inserts a new member to the SQLite database.
        """
        import uuid
        from src.utils.security import require_permission, hash_password
        require_permission("members", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        
        # Parse names
        names = data.get("name", "New Member").split(" ", 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ""
        
        uid = str(uuid.uuid4())
        
        # Insert User
        hashed_password = hash_password("temp_pass_123")
        db.execute(
            "INSERT INTO users (user_id, branch_id, first_name, last_name, email, password_hash, contact_no, address, date_of_birth, gender, marital_status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (uid, branch, first_name, last_name, data.get("email", ""), hashed_password, data.get("phone", ""), data.get("address", ""), data.get("dob", ""), data.get("gender", ""), data.get("marital_status", ""))
        )
        
        # Get Role ID
        role_name = data.get("role", "Member")
        role_rec = db.fetchone("SELECT role_id FROM roles WHERE role_name = ?", (role_name,))
        
        if not role_rec:
            raise ValueError(f"Role '{role_name}' does not exist in roles database.")
            
        role_id = role_rec['role_id']
        db.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)", (uid, role_id))
            
        return True

    @staticmethod
    def get_member_by_id(user_id: str) -> dict:
        """
        Fetches a specific member by ID.
        """
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        search_id = validate_id_search(user_id)
        
        row = db.fetchone(
            "SELECT u.user_id, u.first_name, u.last_name, u.email, u.contact_no, u.address, u.date_of_birth, u.gender, u.marital_status, r.role_name "
            "FROM users u "
            "LEFT JOIN user_roles ur ON u.user_id = ur.user_id "
            "LEFT JOIN roles r ON ur.role_id = r.role_id "
            "WHERE u.user_id LIKE ?",
            (f"{search_id}%",)
        )
        if not row:
            return {}
            
        return {
            "id": row["user_id"],
            "name": f"{row['first_name']} {row['last_name']}".strip(),
            "phone": row["contact_no"] or "",
            "email": row["email"] or "",
            "address": row["address"] or "",
            "dob": row["date_of_birth"] or "",
            "gender": row["gender"] or "Select...",
            "marital_status": row["marital_status"] or "Select...",
            "role": row["role_name"] or "Member",
            "family_id": "F-000" # default mock
        }

    @staticmethod
    def update_member(data: dict) -> bool:
        """
        Updates an existing member in the SQLite database.
        """
        from src.utils.security import require_permission
        require_permission("members", "edit")
        db = DatabaseManager()
        
        names = data.get("name", "").split(" ", 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ""
        
        from src.utils.validators import validate_id_search
        raw_id = validate_id_search(data.get('id'))
        uid = f"{raw_id}%"
        
        db.execute(
            "UPDATE users SET first_name = ?, last_name = ?, contact_no = ?, email = ?, address = ?, date_of_birth = ?, gender = ?, marital_status = ? WHERE user_id LIKE ?",
            (first_name, last_name, data.get("phone", ""), data.get("email", ""), data.get("address", ""), data.get("dob", ""), data.get("gender", ""), data.get("marital_status", ""), uid)
        )
        
        # Note: Role updates would require deleting and re-inserting user_roles, 
        # simplified here for the demo.
        return True
