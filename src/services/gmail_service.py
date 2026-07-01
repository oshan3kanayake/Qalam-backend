"""
gmail_service.py
MMMS - Masjid Mahalla Management System
Gmail REST API service — fetches and sends emails using OAuth2 tokens.
Handles automatic token refresh. All HTTP via urllib.request only.
"""

import json
import base64
import urllib.request
import urllib.error
import email.utils
from email.mime.text import MIMEText
from datetime import datetime, timedelta


class GmailService:
    """
    High-level Gmail API wrapper.
    Every method calls _get_valid_token() to ensure a fresh access token.
    """

    # ── Token management ──────────────────────────────────────────

    @staticmethod
    def _get_valid_token() -> str:
        """
        Read the stored OAuth token, auto-refresh if within 5 minutes
        of expiry, save the refreshed token, and return the access_token.
        Raises RuntimeError if no token is stored.
        """
        from src.database.oauth_token_dao import OAuthTokenDAO
        from src.services.gmail_oauth_service import GmailOAuthService

        token = OAuthTokenDAO.get_token()
        if not token:
            raise RuntimeError("No Gmail account connected. Please sign in first.")

        expires_at_str = token.get("expires_at", "")
        try:
            expires_at = datetime.fromisoformat(expires_at_str)
        except (ValueError, TypeError):
            expires_at = datetime.now()  # Force refresh if unparseable

        # Refresh if within 5 minutes of expiry
        if datetime.now() + timedelta(minutes=5) >= expires_at:
            refresh_token = token.get("refresh_token", "")
            if not refresh_token:
                raise RuntimeError("No refresh token available. Please re-authenticate.")

            result = GmailOAuthService.refresh_access_token(refresh_token)
            new_access = result["access_token"]
            new_expires_in = int(result.get("expires_in", 3600))
            new_expires_at = (
                datetime.now() + timedelta(seconds=new_expires_in)
            ).isoformat(sep=" ", timespec="seconds")

            OAuthTokenDAO.save_token(
                email=token.get("email", ""),
                access_token=new_access,
                refresh_token=refresh_token,
                expires_at=new_expires_at,
            )
            return new_access

        return token["access_token"]

    # ── Fetch emails ──────────────────────────────────────────────

    @staticmethod
    def fetch_emails(max_results: int = 50) -> list:
        """
        Fetch recent emails from the Gmail inbox via REST API.
        Returns list of dicts with keys:
            message_id, sender_name, sender_email, subject, date, body
        """
        token = GmailService._get_valid_token()

        # Step 1: Get message ID list
        url = (
            f"https://gmail.googleapis.com/gmail/v1/users/me/messages"
            f"?maxResults={max_results}"
        )
        req = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {token}"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            listing = json.loads(resp.read().decode("utf-8"))

        messages_meta = listing.get("messages", [])
        if not messages_meta:
            return []

        # Step 2: Fetch each message in full
        results = []
        for meta in messages_meta:
            msg_id = meta["id"]
            try:
                msg_url = (
                    f"https://gmail.googleapis.com/gmail/v1/users/me/messages"
                    f"/{msg_id}?format=full"
                )
                msg_req = urllib.request.Request(
                    msg_url,
                    headers={"Authorization": f"Bearer {token}"},
                    method="GET",
                )
                with urllib.request.urlopen(msg_req, timeout=15) as msg_resp:
                    msg = json.loads(msg_resp.read().decode("utf-8"))

                results.append(GmailService._parse_message(msg))
            except Exception as e:
                print(f"[GmailService] Error fetching message {msg_id}: {e}")
                continue

        return results

    @staticmethod
    def _parse_message(msg: dict) -> dict:
        """Parse a Gmail API message resource into a flat dict."""
        headers = {}
        for h in msg.get("payload", {}).get("headers", []):
            name = h.get("name", "").lower()
            if name in ("from", "subject", "date"):
                headers[name] = h.get("value", "")

        # Parse sender
        from_raw = headers.get("from", "")
        sender_name, sender_email = email.utils.parseaddr(from_raw)

        # Parse date
        date_raw = headers.get("date", "")
        date_str = ""
        try:
            dt = email.utils.parsedate_to_datetime(date_raw)
            date_str = dt.isoformat(sep=" ", timespec="seconds")
        except Exception:
            date_str = date_raw

        # Decode body
        body = GmailService._extract_body(msg.get("payload", {}))

        return {
            "message_id":   msg.get("id", ""),
            "sender_name":  sender_name or sender_email,
            "sender_email": sender_email,
            "subject":      headers.get("subject", "(No Subject)"),
            "date":         date_str,
            "body":         body,
        }

    @staticmethod
    def _extract_body(payload: dict) -> str:
        """
        Extract plain text body from the Gmail message payload.
        Checks payload.body.data first, then recurses into payload.parts.
        """
        # Direct body data
        body_data = payload.get("body", {}).get("data")
        if body_data and payload.get("mimeType", "") == "text/plain":
            return GmailService._decode_base64url(body_data)

        # Multi-part: look for text/plain
        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain":
                data = part.get("body", {}).get("data", "")
                if data:
                    return GmailService._decode_base64url(data)

        # Fallback: recurse into nested parts
        for part in parts:
            nested = GmailService._extract_body(part)
            if nested:
                return nested

        return ""

    @staticmethod
    def _decode_base64url(data: str) -> str:
        """Decode a base64url-encoded string."""
        # Gmail uses URL-safe base64 without padding
        padded = data + "=" * (4 - len(data) % 4)
        try:
            return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
        except Exception:
            return ""

    # ── Send email ────────────────────────────────────────────────

    @staticmethod
    def send_email(to: str, subject: str, body: str) -> bool:
        """
        Send an email via Gmail REST API.
        Constructs an RFC822 MIMEText message, base64url encodes it,
        and POSTs to /gmail/v1/users/me/messages/send.
        Returns True on success.
        """
        token = GmailService._get_valid_token()

        # Get sender email from stored token
        from src.database.oauth_token_dao import OAuthTokenDAO
        token_data = OAuthTokenDAO.get_token()
        sender = token_data.get("email", "") if token_data else ""

        # Build RFC822 message
        msg = MIMEText(body, "plain", "utf-8")
        msg["To"] = to
        msg["From"] = sender
        msg["Subject"] = subject

        # Base64url encode the raw message
        raw_bytes = msg.as_bytes()
        encoded = base64.urlsafe_b64encode(raw_bytes).decode("ascii")

        # POST to Gmail API
        payload = json.dumps({"raw": encoded}).encode("utf-8")
        req = urllib.request.Request(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status in (200, 201)
