import re

def validate_search_query(query: str, allow_empty: bool = False) -> str:
    """
    Validates a search query or filter input.
    - Rejects empty or whitespace-only queries (unless allow_empty=True).
    - Prevents SQL wildcards (%) or other special characters that might trigger unexpected matching or SQL issues.
    - Strips whitespace.
    """
    if query is None:
        if allow_empty:
            return ""
        raise ValueError("Search query cannot be None.")
        
    query_str = str(query).strip()
    if not query_str:
        if allow_empty:
            return ""
        raise ValueError("Search query cannot be empty or blank.")
        
    if "%" in query_str or "_" in query_str:
        raise ValueError("Search query contains invalid characters (wildcards % and _ are not allowed).")
        
    return query_str

def validate_id_search(id_val: str) -> str:
    """
    Validates that a partial or full ID is a valid, non-empty alphanumeric/hyphen/underscore string.
    Rejects any string with SQL wildcards or whitespace.
    """
    if id_val is None:
        raise ValueError("ID is required.")
    id_str = str(id_val).strip()
    if not id_str:
        raise ValueError("ID cannot be empty or blank.")
    
    if not re.match(r"^[a-zA-Z0-9\-_]+$", id_str):
        raise ValueError("ID contains invalid characters. Only alphanumeric characters, hyphens, and underscores are allowed.")
        
    return id_str

from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtCore import QRegularExpression

def get_phone_validator():
    """
    Returns a validator that only allows digits, spaces, +, (, ), and -.
    """
    regex = QRegularExpression(r"^[\d\s\+\(\)\-]*$")
    return QRegularExpressionValidator(regex)

def get_alpha_validator():
    """
    Returns a validator that allows only alphabetical characters, spaces, hyphens, and apostrophes.
    """
    regex = QRegularExpression(r"^[A-Za-z\s\-\']*$")
    return QRegularExpressionValidator(regex)

def get_email_validator():
    """
    Returns a validator for basic email format.
    Allows standard email characters.
    """
    regex = QRegularExpression(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]*$")
    return QRegularExpressionValidator(regex)

def is_valid_email(email_str: str) -> bool:
    """Returns True if the string is a valid email or empty, False otherwise."""
    if not email_str:
        return True
    return bool(re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email_str))

def is_valid_phone(phone_str: str) -> bool:
    """Returns True if the string has at least 7 digits."""
    if not phone_str:
        return False
    digits = re.sub(r"\D", "", phone_str)
    return len(digits) >= 7
