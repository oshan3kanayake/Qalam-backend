"""
oauth_token_dao.py
MMMS - Masjid Mahalla Management System
Data Access Object for OAuth2 tokens stored in the local SQLite database.
"""

from src.database.local_db import DatabaseManager


class OAuthTokenDAO:
    """Manages OAuth2 token persistence in the oauth_tokens table."""

    @staticmethod
    def save_token(
        email: str,
        access_token: str,
        refresh_token: str,
        expires_at: str,
    ):
        """
        Store (or replace) the OAuth token for the Google provider.
        Uses INSERT OR REPLACE keyed on provider='google'.
        """
        db = DatabaseManager()
        db.execute(
            """
            INSERT OR REPLACE INTO oauth_tokens
                (provider, email, access_token, refresh_token, expires_at)
            VALUES ('google', ?, ?, ?, ?)
            """,
            (email, access_token, refresh_token, expires_at),
        )

    @staticmethod
    def get_token() -> dict | None:
        """
        Return the stored Google OAuth token as a dict, or None if
        no token has been saved yet.
        """
        db = DatabaseManager()
        return db.fetchone(
            "SELECT * FROM oauth_tokens WHERE provider = 'google'"
        )

    @staticmethod
    def clear_token():
        """Remove all stored OAuth tokens (disconnect)."""
        db = DatabaseManager()
        db.execute("DELETE FROM oauth_tokens")
