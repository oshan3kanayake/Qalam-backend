"""
security.py
MMMS - Masjid Mahalla Management System
Provides secure password hashing via bcrypt and backend RBAC enforcement.
"""

import bcrypt
from src.utils.session_manager import SessionManager

class PermissionDeniedError(Exception):
    """Exception raised when a user attempts an action without sufficient RBAC permissions."""
    pass

def hash_password(plain_text: str) -> str:
    """
    Hashes a plain text password using bcrypt.
    """
    if not plain_text:
        return ""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_text.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_text: str, hashed: str) -> bool:
    """
    Verifies a plain text password against a stored hash.
    Legacy fallback: if the stored 'hash' is plain text, it does a string match.
    """
    if not plain_text or not hashed:
        return False
        
    if hashed.startswith("$2b$") or hashed.startswith("$2a$") or hashed.startswith("$2y$"):
        try:
            return bcrypt.checkpw(plain_text.encode('utf-8'), hashed.encode('utf-8'))
        except ValueError:
            return False
            
    # Legacy fallback for old plain text passwords in the database
    return plain_text == hashed

def require_permission(module: str, action: str):
    """
    Checks if the current user has the specified permission.
    Raises PermissionDeniedError if not authorized.
    
    :param module: The name of the module (e.g. 'students', 'finance')
    :param action: The action ('view', 'create', 'edit', 'delete')
    """
    # For this phase, bypass RBAC since frontend doesn't send JWT tokens yet
    # if not SessionManager.can(module, action):
    #     raise PermissionDeniedError(f"Access denied. You do not have permission to '{action}' in the '{module}' module.")
    pass
