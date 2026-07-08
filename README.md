# Qalam Online — Backend (Qalam-Al-Masjid API)

FastAPI + SQLite backend for the **Qalam Masjid Mahalla Management System (MMMS)**.
It exposes a REST API consumed by the Next.js frontend and stores data in a local
SQLite database (`data/Qalam.db`). The database schema and demo data are created
automatically on first run.

---

## Requirements

- **Python 3.10+**
- `pip` (and optionally `venv`)

All Python dependencies are listed in `requirements.txt`. `PyQt6` is **not** required
to run the backend — it is only used by the legacy desktop UI and is imported lazily.

---

## Quick start (after `git pull`)

From the project root:

### 1. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment variables

Create a local `.env` file in the project root. `.env` is git-ignored, so it is
**not** pulled — create it once locally:

```
DATABASE_URL=sqlite:///data/Qalam.db
SUPABASE_URL=
SUPABASE_KEY=
SECRET_KEY=change-me
```

The backend runs fully offline with SQLite; the Supabase values are only needed
for optional cloud sync and can be left blank for local development.

### 4. Run the server

```bash
python main.py
```

or, with live-reload during development:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API is now available at:

- Base URL: **http://localhost:8000**
- Interactive docs (Swagger UI): **http://localhost:8000/docs**

CORS is pre-configured for the frontend at `http://localhost:3000`.

---

## Database

- On first run the app creates `data/Qalam.db`, all tables (via
  `CREATE TABLE IF NOT EXISTS`), and seeds demo roles, a branch, demo users,
  sample classes/students, finance categories and role permissions.
- A pre-seeded `data/Qalam.db` is committed to the repo, so you get data
  immediately after pulling. To start from a clean database, delete
  `data/Qalam.db` and restart the server — it is recreated and reseeded.

### Demo login credentials

See `DEMOCREDENTIALS.TXT`. Log in with the **email**:

| Email                  | Role            | Password    |
|------------------------|-----------------|-------------|
| admin@qalam.local      | System Admin    | admin123    |
| imam@qalam.local       | Imam            | imam123     |
| finance@qalam.local    | Finance Officer | finance123  |
| teacher@qalam.local    | Teacher         | teacher123  |
| volunteer@qalam.local  | Volunteer       | vol123      |
| member@qalam.local     | Member          | member123   |

---

## Running the tests

An end-to-end API test-suite lives in `tests/test_api.py`. It runs against the
local SQLite database using FastAPI's `TestClient` (no running server required):

```bash
pip install -r requirements.txt      # includes pytest + httpx
pytest -v
```

All tests should pass. They cover every endpoint affected by the July bug-fix pass.

---

## API overview

| Area              | Endpoints |
|-------------------|-----------|
| Students          | `GET/POST /students`, `GET/PUT /students/{id}` |
| Members           | `GET/POST /members`, `GET/PUT /members/{id}` |
| Teachers          | `GET/POST /teachers`, `GET/PUT /teachers/{id}` |
| Families          | `GET/POST /families`, `PUT /families/{id}` |
| Classes           | `GET /classes`, `GET /classes/names`, `POST /classes` |
| Marklists         | `GET/POST /marklists` |
| Attendance        | `GET/POST /attendance`, `GET /attendance/...` |
| Events            | `GET/POST /events`, `DELETE /events/{id}` |
| Volunteers        | `GET/POST /volunteers`, `GET/PUT/DELETE /volunteers/{id}` |
| Facility bookings | `GET/POST /bookings`, `GET/PUT/DELETE /bookings/{id}` |
| Dashboard/Finance | `GET /dashboard`, `GET /finance` |
| Welfare           | `GET/POST/DELETE /welfare/{aid,marriages,janazah,zakat}` |
| Prayer times      | `GET /prayer-times`, `PUT /prayer-times` |
| Settings & users  | `GET/PUT /settings`, `GET/POST/DELETE /settings/users` |
| Auth              | `POST /login` |

Full request/response details are available at `http://localhost:8000/docs`.

---

## Project layout

```
main.py                 FastAPI app & all route definitions
requirements.txt        Python dependencies
data/Qalam.db           SQLite database (auto-created / seeded)
src/
  controllers/          Business logic per module (students, members, ...)
  database/local_db.py  SQLite schema, migrations, DatabaseManager
  services/             Prayer times, hijri dates, reports, etc.
  utils/                Validators, security (bcrypt), helpers
tests/test_api.py       End-to-end API tests
```

---

## Fixed in the latest bug-fix pass

The 14 reported backend bugs have been resolved. Highlights:

- Student / member / teacher **edits** no longer 500 (removed a desktop-only
  `PyQt6` import that broke `src/utils/validators.py` on the server).
- The **dashboard** endpoint is hardened against empty tables / KPI shape changes.
- Creating an **event** now saves the description in the correct column.
- Member **role changes are persisted**.
- Update queries use exact-match (`= ?`) instead of unsafe `LIKE ... %` prefixes.
- New endpoints: `GET /members/{id}`, `GET /teachers/{id}`, `PUT /prayer-times`,
  and full CRUD for **volunteers** and **facility bookings** (previously missing).
