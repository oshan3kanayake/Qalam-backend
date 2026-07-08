"""
tests/test_api.py
End-to-end API tests for the Qalam-Al-Masjid backend.

These tests exercise every endpoint that was touched by the July bug-fix pass
(the 14 backend bugs in the bug report) plus a few smoke checks. They run
entirely against the local SQLite database using FastAPI's TestClient — no
network and no running uvicorn server are required.

Run from the project root:

    pytest -v
    # or
    python -m pytest tests/test_api.py -v

The suite is self-contained: it creates its own fresh records where needed and
cleans them up, so it is safe to run repeatedly.
"""

import uuid
import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


# ── Helpers ───────────────────────────────────────────────────────
def _first_student_id():
    students = client.get("/students").json()
    assert students, "expected at least one seeded student"
    return students[0][-1]  # last tuple element is the full student_id


def _admin_member_id():
    """Return the user_id of the seeded admin member (stable across runs)."""
    members = client.get("/members").json()
    assert members, "expected at least one seeded member"
    return members[0][-1]


# ── Bug #1: dashboard no longer 500s ──────────────────────────────
def test_dashboard_ok():
    r = client.get("/dashboard")
    assert r.status_code == 200
    body = r.json()
    for key in ("students", "members", "upcoming_events", "finance_total"):
        assert key in body


# ── Bug #2: editing a student succeeds (was 500 via PyQt6 import) ──
def test_update_student_ok():
    sid = _first_student_id()
    r = client.put(f"/students/{sid}", json={"gender": "Female"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "success"


# ── Bug #3 + #11: editing a member succeeds and role is persisted ─
def test_update_member_and_role_persist():
    mid = _admin_member_id()
    # Read the current profile so we can restore email (unique) afterwards.
    before = client.get(f"/members/{mid}").json()

    r = client.put(f"/members/{mid}", json={
        "name": "Admin Renamed",
        "email": before.get("email", ""),
        "role": "Imam",
    })
    assert r.status_code == 200, r.text

    after = client.get(f"/members/{mid}").json()
    assert after["name"] == "Admin Renamed"
    assert after["role"] == "Imam"  # Bug #11: role change is now saved

    # Restore original name/role so the test is idempotent.
    client.put(f"/members/{mid}", json={
        "name": before["name"],
        "email": before.get("email", ""),
        "role": before.get("role", "Member"),
    })


# ── Bug #4 + #10: create teacher, edit it, fetch single profile ───
def test_teacher_create_update_get():
    email = f"t_{uuid.uuid4().hex[:8]}@qalam.local"
    r = client.post("/teachers", json={
        "name": "Ustadh Test", "phone": "0770000000", "email": email,
        "gender": "Male", "position": "Quran Teacher",
    })
    assert r.status_code == 200, r.text

    teachers = client.get("/teachers").json()
    tid = teachers[0][-1]

    # Partial edit (no email) must not 500 (Bug #4) and must not wipe email.
    r = client.put(f"/teachers/{tid}", json={"name": "Ustadh Updated", "phone": "0771111111"})
    assert r.status_code == 200, r.text

    prof = client.get(f"/teachers/{tid}").json()  # Bug #10
    assert prof.get("first_name") == "Ustadh"
    assert prof.get("email")  # email preserved


# ── Bug #5: event description saved in the right column ───────────
def test_event_description_not_corrupted():
    name = f"Event {uuid.uuid4().hex[:6]}"
    r = client.post("/events", json={
        "name": name, "date_greg": "2026-09-10", "time": "19:00",
        "location": "Main Hall", "event_type": "Religious",
        "description": "Evening of remembrance",
    })
    assert r.status_code == 200, r.text
    eid = r.json()["event_id"]

    ev = [e for e in client.get("/events").json() if e.get("event_name") == name][0]
    assert ev.get("description") == "Evening of remembrance"
    assert ev.get("status") == "Planning"   # not overwritten by description

    client.delete(f"/events/{eid}")


# ── Bug #8: prayer times can be updated and persist ──────────────
def test_prayer_times_update():
    r = client.put("/prayer-times", json={
        "date": "2026-07-08", "fajr": "04:45", "sunrise": "06:05",
        "dhuhr": "12:15", "asr": "15:30", "maghrib": "18:40", "isha": "20:00",
    })
    assert r.status_code == 200, r.text
    assert r.json()["result"]["fajr"] == "04:45"


# ── Bug #6: volunteers backend full CRUD ─────────────────────────
def test_volunteers_crud():
    r = client.post("/volunteers", json={
        "name": "Aisha Volunteer", "phone": "0759999999",
        "role": "Welfare", "status": "Active",
    })
    assert r.status_code == 200, r.text
    vid = r.json()["volunteer_id"]

    assert any(v["volunteer_id"] == vid for v in client.get("/volunteers").json())

    r = client.put(f"/volunteers/{vid}", json={"status": "Inactive"})
    assert r.status_code == 200
    assert client.get(f"/volunteers/{vid}").json()["status"] == "Inactive"

    r = client.delete(f"/volunteers/{vid}")
    assert r.status_code == 200


# ── Bug #7: bookings backend full CRUD ───────────────────────────
def test_bookings_crud():
    r = client.post("/bookings", json={
        "facility": "Main Hall", "requester_name": "Yusuf",
        "booking_date": "2026-07-20", "start_time": "10:00",
        "end_time": "12:00", "purpose": "Nikah", "attendees": "50",
    })
    assert r.status_code == 200, r.text
    bid = r.json()["booking_id"]

    r = client.put(f"/bookings/{bid}", json={"status": "Approved"})
    assert r.status_code == 200
    assert client.get(f"/bookings/{bid}").json()["status"] == "Approved"

    r = client.delete(f"/bookings/{bid}")
    assert r.status_code == 200


# ── Bug #9: fetch a single member's full profile ─────────────────
def test_get_single_member():
    mid = _admin_member_id()
    r = client.get(f"/members/{mid}")
    assert r.status_code == 200
    assert r.json().get("id") == mid


# ── Bugs #12-14: exact-match updates (validators reject wildcards) ─
def test_id_validation_rejects_wildcards():
    from src.utils.validators import validate_id_search
    with pytest.raises(ValueError):
        validate_id_search("abc%")
    assert validate_id_search("abc-123_XYZ") == "abc-123_XYZ"


# ── Smoke: login works ───────────────────────────────────────────
def test_login_smoke():
    r = client.post("/login", json={"username": "admin@qalam.local", "password": "admin123"})
    assert r.status_code == 200
    assert r.json().get("status") == "success"
