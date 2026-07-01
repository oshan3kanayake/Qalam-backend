from src.database.local_db import DatabaseManager


class AuthController:
    @staticmethod
    def authenticate(username: str, password: str) -> dict | None:
        """
        Validates the username and password against the SQLite database.
        Supports login by email, phone, registration number, or first name.
        """
        # Ensure credentials are provided and not empty/whitespace-only
        if not username or not password:
            return None

        username_clean = username.strip()
        password_clean = password.strip()

        if not username_clean or not password_clean:
            return None

        try:
            from src.utils.security import verify_password, hash_password
            db = DatabaseManager()
            user = db.fetchone(
                "SELECT u.user_id, u.first_name, u.password_hash, r.role_name "
                "FROM users u "
                "JOIN user_roles ur ON u.user_id = ur.user_id "
                "JOIN roles r ON ur.role_id = r.role_id "
                "WHERE LOWER(u.first_name) = ? OR LOWER(u.email) = ? OR u.contact_no = ? OR u.registration_number = ?",
                (username_clean.lower(), username_clean.lower(), username_clean, username_clean)
            )

            if user:
                hashed_pw = user.get("password_hash")
                if verify_password(password_clean, hashed_pw):
                    # Upgrade legacy plain text passwords to bcrypt
                    if not (hashed_pw and (hashed_pw.startswith("$2b$") or hashed_pw.startswith("$2a$") or hashed_pw.startswith("$2y$"))):
                        new_hash = hash_password(password_clean)
                        db.execute("UPDATE users SET password_hash = ? WHERE user_id = ?", (new_hash, user.get("user_id")))

                    first_name = user.get("first_name")
                    role_name = user.get("role_name")

                    # Safeguard against unexpected NULL values in the database
                    if not first_name or not role_name:
                        return None

                    normalized_role = " ".join(word.capitalize()
                                               for word in str(role_name).strip().split())
                    return {"name": str(first_name), "role": normalized_role}
            return None
        except Exception as e:
            # Propagate the error so the UI can distinguish between invalid credentials and database connection failures
            raise RuntimeError(f"Database error during authentication: {e}")

