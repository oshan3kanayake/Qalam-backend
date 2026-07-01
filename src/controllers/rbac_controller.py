from src.database.local_db import DatabaseManager

class RBACController:
    MODULES = [
        "dashboard", "members", "students", "teachers", "families",
        "attendance", "marklist", "finance", "welfare",
        "calendar", "jumuah", "tarawih", "communication", "reports", "settings"
    ]

    @staticmethod
    def get_permissions_matrix() -> dict:
        """
        Returns {role_name: {module: {can_view, can_create, can_edit, can_delete}}}
        """
        db = DatabaseManager()
        rows = db.fetchall("SELECT * FROM role_permissions")
        
        matrix = {}
        for row in rows:
            role = row["role_name"]
            mod = row["module"]
            if role not in matrix:
                matrix[role] = {}
            matrix[role][mod] = {
                "can_view": bool(row["can_view"]),
                "can_create": bool(row["can_create"]),
                "can_edit": bool(row["can_edit"]),
                "can_delete": bool(row["can_delete"])
            }
        return matrix

    @staticmethod
    def get_role_permissions(role_name: str) -> dict:
        """
        Returns {module: {can_view, can_create, can_edit, can_delete}} for a given role.
        """
        db = DatabaseManager()
        rows = db.fetchall(
            "SELECT * FROM role_permissions WHERE role_name = ?",
            (role_name,)
        )
        perms = {}
        for row in rows:
            perms[row["module"]] = {
                "can_view": bool(row["can_view"]),
                "can_create": bool(row["can_create"]),
                "can_edit": bool(row["can_edit"]),
                "can_delete": bool(row["can_delete"])
            }
        return perms

    @staticmethod
    def set_permission(role_name: str, module: str, can_view: bool, can_create: bool, can_edit: bool, can_delete: bool):
        """
        Upserts a single permission row.
        """
        db = DatabaseManager()
        
        # SQLite UPSERT
        query = """
            INSERT INTO role_permissions (role_name, module, can_view, can_create, can_edit, can_delete)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(role_name, module) DO UPDATE SET
                can_view = excluded.can_view,
                can_create = excluded.can_create,
                can_edit = excluded.can_edit,
                can_delete = excluded.can_delete
        """
        db.execute(query, (
            role_name, module,
            1 if can_view else 0,
            1 if can_create else 0,
            1 if can_edit else 0,
            1 if can_delete else 0
        ))
        
        # We don't directly update the SessionManager here because a single user
        # changing permissions from the settings page shouldn't instantly apply to themselves
        # unless they relogin, or we explicitly refresh. For simplicity, we just save to DB.
