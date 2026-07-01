"""
community_mail_controller.py
MMMS - Masjid Mahalla Management System
Controller for Community Mail – members submitting messages to Masjid management.
"""

import uuid
from datetime import datetime
from src.database.local_db import DatabaseManager


class CommunityMailController:

    @staticmethod
    def submit_mail(data: dict) -> str:
        """
        Insert a new community mail row and queue it for cloud relay.
        data keys: sender_name (required), sender_phone, sender_email,
                   subject (required), message (required)
        Returns the generated mail_id.
        """
        db = DatabaseManager()
        mail_id = str(uuid.uuid4())
        db.execute(
            """
            INSERT INTO community_mails
                (mail_id, sender_name, sender_phone, sender_email,
                 subject, message, status, sync_queued)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending', 1)
            """,
            (
                mail_id,
                data.get("sender_name", "").strip(),
                data.get("sender_phone", ""),
                data.get("sender_email", ""),
                data.get("subject", "").strip(),
                data.get("message", "").strip(),
            ),
        )
        return mail_id

    @staticmethod
    def get_all_mails() -> list:
        """Return all community mails, newest first."""
        db = DatabaseManager()
        return db.fetchall(
            "SELECT * FROM community_mails ORDER BY submitted_at DESC"
        )

    @staticmethod
    def get_pending_mails() -> list:
        """Return mails that are Pending AND queued for cloud relay."""
        db = DatabaseManager()
        return db.fetchall(
            "SELECT * FROM community_mails WHERE status = 'Pending' AND sync_queued = 1"
        )

    @staticmethod
    def mark_sent(mail_id: str):
        """Mark a mail as successfully relayed to the cloud."""
        db = DatabaseManager()
        db.execute(
            """
            UPDATE community_mails
               SET status = 'Sent',
                   sent_at = ?,
                   sync_queued = 0
             WHERE mail_id = ?
            """,
            (datetime.now().isoformat(sep=" ", timespec="seconds"), mail_id),
        )

    @staticmethod
    def mark_failed(mail_id: str):
        """Mark a mail relay as failed (will not auto-retry unless requeue() is called)."""
        db = DatabaseManager()
        db.execute(
            """
            UPDATE community_mails
               SET status = 'Failed',
                   sync_queued = 0
             WHERE mail_id = ?
            """,
            (mail_id,),
        )

    @staticmethod
    def requeue(mail_id: str):
        """Re-queue a failed mail for another relay attempt."""
        db = DatabaseManager()
        db.execute(
            """
            UPDATE community_mails
               SET status = 'Pending',
                   sync_queued = 1
             WHERE mail_id = ?
            """,
            (mail_id,),
        )

    @staticmethod
    def upsert_received_mail(data: dict):
        """
        Insert a mail received from Gmail IMAP into the local DB.
        Uses INSERT OR IGNORE so repeated syncs don't create duplicates.
        The mail_id should be the email's Message-ID header.

        data keys: mail_id, sender_name, sender_email, sender_phone,
                   subject, message, submitted_at, status, sync_queued
        """
        db = DatabaseManager()
        db.execute(
            """
            INSERT OR IGNORE INTO community_mails
                (mail_id, sender_name, sender_phone, sender_email,
                 subject, message, submitted_at, status, sync_queued)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("mail_id", ""),
                data.get("sender_name", ""),
                data.get("sender_phone", ""),
                data.get("sender_email", ""),
                data.get("subject", ""),
                data.get("message", ""),
                data.get("submitted_at", ""),
                data.get("status", "Received"),
                data.get("sync_queued", 0),
            ),
        )