"""
sync_service.py
MMMS - Masjid Mahalla Management System
SyncAgent: lightweight QTimer-driven background agent that relays
community mails to the cloud at regular intervals.
"""

from PyQt6.QtCore import QObject, QTimer


class SyncAgent(QObject):
    """
    Lightweight background agent that runs inside the Qt event loop.
    Uses a QTimer — no threads, no sub-processes.

    On every tick it calls EmailService.relay_pending_mails().
    Each operation is wrapped in try/except so a failure never crashes the app.
    """

    def __init__(self, interval_seconds: int = 300, parent=None):
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.setInterval(interval_seconds * 1000)
        self._timer.timeout.connect(self._on_tick)

    # ── Public API ────────────────────────────────────────────────

    def start(self):
        """Start the timer and immediately perform the first sync tick."""
        self._timer.start()
        self._on_tick()

    def stop(self):
        """Stop the background sync timer."""
        self._timer.stop()

    # ── Internal ──────────────────────────────────────────────────

    def _on_tick(self):
        """Called on every timer interval. Must never raise."""
        pass  # Email relay removed — Gmail now uses OAuth2 REST API