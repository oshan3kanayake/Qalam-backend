from src.database.local_db import DatabaseManager
import uuid


class FamilyController:
    @staticmethod
    def get_all_families() -> list:
        """
        Fetches all households from the SQLite database.
        Falls back to deriving families from users if households table is empty.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT household_id, household_name, head_of_household, address, member_count, status "
            "FROM households ORDER BY created_at DESC"
        )

        if rows:
            families = []
            for i, r in enumerate(rows):
                fid = f"F-{str(i + 1).zfill(3)}"
                color = "#10b981" if r['status'] == 'Active' else "#f59e0b"
                families.append((
                    fid,
                    r['household_name'],
                    r['head_of_household'] or "Unknown",
                    r['address'] or "No address registered",
                    r['member_count'],
                    r['status'],
                    color,
                    r['household_id']
                ))
            return families

        # Fallback: derive households from users table
        rows = db.fetchall(
            "SELECT u.user_id, u.first_name, u.last_name, u.address, r.role_name "
            "FROM users u "
            "JOIN user_roles ur ON u.user_id = ur.user_id "
            "JOIN roles r ON ur.role_id = r.role_id "
            "ORDER BY u.created_at DESC"
        )
        families = []
        for i, r in enumerate(rows):
            fid = f"F-{str(i + 1).zfill(3)}"
            head = f"{r['first_name']} {r['last_name']}"
            families.append((
                fid,
                f"{r['last_name']} Household",
                head,
                r['address'] or "No address registered",
                1,
                "Active",
                "#10b981",
                r['user_id']
            ))
        return families

    @staticmethod
    def add_family(data: dict) -> bool:
        """
        Inserts a new household into the SQLite database.
        """
        from src.utils.security import require_permission
        require_permission("families", "create")
        db = DatabaseManager()
        branch_rec = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_rec['branch_id'] if branch_rec else str(uuid.uuid4())

        hid = str(uuid.uuid4())
        try:
            members = int(data.get("member_count", 1))
        except (ValueError, TypeError):
            members = 1

        db.execute(
            "INSERT INTO households (household_id, branch_id, household_name, head_of_household, "
            "address, area, phone, member_count, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (hid, branch, data.get("name", "Unnamed Household"), data.get("head", ""),
             data.get("address", ""), data.get("area", ""), data.get("phone", ""),
             members, "Active")
        )
        
        # Insert inline members if any
        members_list = data.get("members_list", [])
        for m in members_list:
            mid = str(uuid.uuid4())
            db.execute(
                "INSERT INTO family_members (member_id, household_id, first_name, last_name, relationship) "
                "VALUES (?, ?, ?, ?, ?)",
                (mid, hid, m.get("name"), "", m.get("relationship", "Member"))
            )
            
        return hid

    @staticmethod
    def get_family_by_id(family_id: str) -> dict:
        """
        Fetches a specific household by ID.
        """
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        search_id = validate_id_search(family_id)
        
        row = db.fetchone(
            "SELECT household_id, household_name, head_of_household, address, area, phone, member_count "
            "FROM households WHERE household_id LIKE ?",
            (f"{search_id}%",)
        )
        if not row:
            return {}
            
        return {
            "id": row["household_id"],
            "name": row["household_name"],
            "head": row["head_of_household"] or "",
            "address": row["address"] or "",
            "area": row["area"] or "",
            "phone": row["phone"] or "",
            "members": row["member_count"] or 1
        }

    @staticmethod
    def update_family(data: dict) -> bool:
        """
        Updates an existing household in the SQLite database.
        """
        from src.utils.security import require_permission
        require_permission("families", "edit")
        db = DatabaseManager()
        from src.utils.validators import validate_id_search
        fid = validate_id_search(data.get("id"))

        try:
            members = int(data.get("members", 1))
        except (ValueError, TypeError):
            members = 1

        # household_id is stored as first 8 chars in the UI — use LIKE for partial match
        db.execute(
            "UPDATE households SET household_name = ?, head_of_household = ?, "
            "address = ?, phone = ?, member_count = ? WHERE household_id LIKE ?",
            (data.get("name", ""), data.get("head", ""), data.get("address", ""),
             data.get("phone", ""), members, f"{fid}%")
        )
        return True

    @staticmethod
    def get_family_members(household_id: str) -> list:
        """
        Fetches members of a specific household.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT first_name, last_name, relationship FROM family_members WHERE household_id = ?",
            (household_id,)
        )
        return [{"first_name": r["first_name"], "last_name": r["last_name"] or "", "relationship": r["relationship"]} for r in rows]

