"""
gmail_oauth_service.py
MMMS - Masjid Mahalla Management System
Google OAuth2 Desktop App flow for Gmail integration.
All HTTP calls use Python stdlib urllib.request — no third-party libraries.
"""

import json
import threading
import urllib.parse
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

# ── OAuth2 Credentials (Desktop App) ─────────────────────────────────────────
# Secrets are read from environment variables (.env) — never hard-code them in
# source, or GitHub push protection will (correctly) block the push.
import os

CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
REDIRECT_URI  = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8080/callback")
SCOPES        = ["https://mail.google.com/"]


class GmailOAuthService:
    """Handles the Google OAuth2 authorization flow for Gmail."""

    @staticmethod
    def get_auth_url() -> str:
        """Build and return the Google OAuth2 authorization URL."""
        params = urllib.parse.urlencode({
            "client_id":     CLIENT_ID,
            "redirect_uri":  REDIRECT_URI,
            "response_type": "code",
            "scope":         " ".join(SCOPES),
            "access_type":   "offline",
            "prompt":        "consent",
        })
        return f"https://accounts.google.com/o/oauth2/v2/auth?{params}"

    @staticmethod
    def exchange_code(code: str) -> dict:
        """
        Exchange an authorization code for tokens.
        POSTs to https://oauth2.googleapis.com/token.
        Returns dict with access_token, refresh_token, expires_in.
        """
        data = urllib.parse.urlencode({
            "client_id":     CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "code":          code,
            "redirect_uri":  REDIRECT_URI,
            "grant_type":    "authorization_code",
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    @staticmethod
    def refresh_access_token(refresh_token: str) -> dict:
        """
        Refresh an expired access token.
        Returns dict with new access_token and expires_in.
        """
        data = urllib.parse.urlencode({
            "client_id":     CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "refresh_token": refresh_token,
            "grant_type":    "refresh_token",
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    @staticmethod
    def get_email_address(access_token: str) -> str:
        """
        Retrieve the authenticated user's email address.
        GETs https://gmail.googleapis.com/gmail/v1/users/me/profile
        """
        req = urllib.request.Request(
            "https://gmail.googleapis.com/gmail/v1/users/me/profile",
            headers={"Authorization": f"Bearer {access_token}"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                info = json.loads(resp.read().decode("utf-8"))
                return info.get("emailAddress", "")
        except urllib.error.HTTPError as e:
            try:
                err_body = json.loads(e.read().decode("utf-8"))
                msg = err_body.get("error", {}).get("message", "Unknown error")
                raise Exception(f"Google API Error: {msg}")
            except Exception as parse_e:
                if isinstance(parse_e, Exception) and str(parse_e).startswith("Google API Error:"):
                    raise parse_e
                raise Exception(f"HTTP Error {e.code}: {e.reason}")

    @staticmethod
    def start_local_server(callback: callable):
        """
        Start a temporary HTTP server on localhost:8080 in a daemon thread.
        When the redirect hits /callback?code=XXXX, extracts the code,
        calls callback(code), and shuts the server down immediately.
        """
        server_ref = {"server": None}

        class _CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                parsed = urllib.parse.urlparse(self.path)
                params = urllib.parse.parse_qs(parsed.query)

                if parsed.path == "/callback" and "code" in params:
                    code = params["code"][0]

                    # Send a user-friendly response page
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(
                        b"<html><body style='font-family:Inter,sans-serif;"
                        b"text-align:center;padding:60px;'>"
                        b"<h2>&#9989; Authentication Successful</h2>"
                        b"<p>You can close this tab and return to Qalam.</p>"
                        b"</body></html>"
                    )

                    # Fire callback and shutdown
                    callback(code)
                    threading.Thread(
                        target=server_ref["server"].shutdown, daemon=True
                    ).start()
                else:
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(b"Missing authorization code.")

            def log_message(self, format, *args):
                """Suppress default HTTP log output."""
                pass

        server = HTTPServer(("localhost", 8080), _CallbackHandler)
        server_ref["server"] = server

        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
