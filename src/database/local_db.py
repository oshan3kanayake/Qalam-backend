import sqlite3
import os
import uuid
from datetime import date
from typing import Dict, List, Any

class DatabaseError(RuntimeError):
    """Custom exception for database integrity, operational, or connection failures."""
    pass

DB_PATH = os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "..", "..", "data", "Qalam.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS masjid_branches (
    branch_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT,
    contact_email TEXT,
    contact_phone TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    address TEXT,
    contact_no TEXT,
    registration_number TEXT UNIQUE,
    date_of_birth TEXT,
    age INTEGER,
    gender TEXT,
    alternate_phone TEXT,
    marital_status TEXT,
    occupation TEXT,
    blood_group TEXT,
    emergency_contact TEXT,
    medical_notes TEXT,
    join_date TEXT,
    status TEXT DEFAULT 'Active',
    is_profile_public BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS teacher_profiles (
    teacher_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    registration_number TEXT UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth TEXT,
    age INTEGER,
    gender TEXT,
    position TEXT,
    appointment_date TEXT,
    salary REAL DEFAULT 0,
    payment_method TEXT,
    bank_account TEXT,
    qualification TEXT,
    specialization TEXT,
    phone TEXT,
    address TEXT,
    emergency_contact TEXT,
    join_date TEXT,
    status TEXT DEFAULT 'Active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id TEXT,
    role_id INTEGER,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS donations (
    donation_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    user_id TEXT,
    amount REAL NOT NULL,
    payment_method TEXT NOT NULL,
    status TEXT DEFAULT 'completed',
    transaction_reference TEXT,
    transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS financial_transactions (
    transaction_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    description TEXT,
    recorded_by TEXT,
    transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS classes (
    class_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    class_name TEXT NOT NULL,
    teacher_id TEXT,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth TEXT,
    age INTEGER,
    gender TEXT,
    family_id TEXT,
    parent_guardian TEXT,
    parent_phone TEXT,
    class_id TEXT,
    quran_progress TEXT,
    hifz_progress INTEGER DEFAULT 0,
    current_juz_number INTEGER,
    juz_start_date TEXT,
    juz_completion_date TEXT,
    memorized_surahs TEXT,
    memorized_juz TEXT,
    memorization_percentage REAL,
    tajweed_level TEXT,
    arabic_reading_level TEXT,
    islamic_studies_topic TEXT,
    special_achievements TEXT,
    teacher_notes TEXT,
    attendance_pct INTEGER DEFAULT 100,
    special_needs TEXT,
    enrollment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(class_id) ON DELETE SET NULL,
    FOREIGN KEY (family_id) REFERENCES households(household_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS households (
    household_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    household_name TEXT NOT NULL,
    head_of_household TEXT,
    address TEXT,
    area TEXT,
    phone TEXT,
    member_count INTEGER DEFAULT 1,
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'Active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS family_members (
    member_id TEXT PRIMARY KEY,
    household_id TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT,
    relationship TEXT,
    is_student BOOLEAN DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (household_id) REFERENCES households(household_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attendance_records (
    attendance_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    student_id TEXT NOT NULL,
    class_id TEXT,
    teacher_id TEXT,
    attendance_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Present',
    check_in_time TEXT,
    notes TEXT,
    recorded_by TEXT,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(class_id) ON DELETE SET NULL,
    FOREIGN KEY (teacher_id) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS marklists (
    marklist_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    item_type TEXT,
    distribution_type TEXT,
    target_group TEXT,
    quantity_per_target INTEGER,
    start_date DATE,
    end_date DATE,
    notes TEXT,
    created_by TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS marklist_records (
    record_id TEXT PRIMARY KEY,
    marklist_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    target_type TEXT NOT NULL,
    received_by TEXT,
    received_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    status TEXT DEFAULT 'Received',
    FOREIGN KEY (marklist_id) REFERENCES marklists(marklist_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT
);

CREATE TABLE IF NOT EXISTS jumuah_records (
    record_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    date TEXT NOT NULL,
    imam_name TEXT,
    khutbah_topic TEXT,
    khutbah_summary TEXT,
    khutbah_language TEXT,
    first_azan_time TEXT,
    khutbah_start_time TEXT,
    iqamah_time TEXT,
    prayer_end_time TEXT,
    attendance_count INTEGER DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tarawih_records (
    record_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    date TEXT NOT NULL,
    night_number INTEGER,
    total_attendees INTEGER DEFAULT 0,
    men_count INTEGER DEFAULT 0,
    women_count INTEGER DEFAULT 0,
    children_count INTEGER DEFAULT 0,
    juz_recited INTEGER,
    imam_name TEXT,
    duration_minutes INTEGER DEFAULT 0,
    weather TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS login_history (
    history_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    user_id TEXT,
    username TEXT,
    success BOOLEAN DEFAULT 0,
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    ip_address TEXT,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- ═══════════════════════════════════════════════════════════════
-- FINANCE MODULE — Categories, Assets, Liabilities
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS finance_categories (
    category_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    name TEXT NOT NULL,
    category_type TEXT NOT NULL,           -- 'Income' or 'Expense'
    is_default BOOLEAN DEFAULT 0,
    is_recurring BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    asset_name TEXT NOT NULL,
    category TEXT,
    purchase_date TEXT,
    purchase_price REAL DEFAULT 0,
    current_value REAL DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS liabilities (
    liability_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    liability_name TEXT NOT NULL,
    creditor TEXT,
    amount_owed REAL DEFAULT 0,
    monthly_payment REAL DEFAULT 0,
    due_date TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

-- ═══════════════════════════════════════════════════════════════
-- WELFARE MODULE — Aid, Janazah, Marriage, Zakat Distribution
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS welfare_applications (
    application_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    applicant_name TEXT NOT NULL,
    family_id TEXT,
    reason TEXT NOT NULL,                  -- Medical/Education/Food/Rent
    amount_requested REAL DEFAULT 0,
    amount_disbursed REAL DEFAULT 0,
    status TEXT DEFAULT 'Pending',         -- Pending/Approved/Rejected/Disbursed
    review_notes TEXT,
    reviewed_by TEXT,
    disbursed_by TEXT,
    application_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE,
    FOREIGN KEY (family_id) REFERENCES households(household_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS janazah_records (
    janazah_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    deceased_name TEXT NOT NULL,
    date_of_death TEXT,
    time_of_death TEXT,
    age INTEGER,
    gender TEXT,
    family_contact TEXT,
    prayer_time TEXT,
    burial_location TEXT,
    imam TEXT,
    body_prep_done BOOLEAN DEFAULT 0,
    shrouding_done BOOLEAN DEFAULT 0,
    transport_done BOOLEAN DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS marriage_records (
    marriage_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    groom_name TEXT NOT NULL,
    groom_member_id TEXT,
    bride_name TEXT NOT NULL,
    bride_member_id TEXT,
    marriage_date TEXT,
    mahr TEXT,
    venue TEXT,
    imam_qadi TEXT,
    services_provided TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS zakat_distributions (
    distribution_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    recipient_name TEXT NOT NULL,
    amount REAL NOT NULL,
    distribution_date TEXT,
    category TEXT,                          -- Food/Rent/Medical/Education/Other
    notes TEXT,
    recorded_by TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

-- ═══════════════════════════════════════════════════════════════
-- CALENDAR MODULE — Prayer Times, Events, Tasks
-- ═══════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS prayer_time_cache (
    cache_id TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    fajr TEXT,
    sunrise TEXT,
    dhuhr TEXT,
    asr TEXT,
    maghrib TEXT,
    isha TEXT,
    method INTEGER DEFAULT 5,
    latitude REAL DEFAULT 6.9271,
    longitude REAL DEFAULT 79.8612,
    fetched_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS islamic_events (
    event_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    event_name TEXT NOT NULL,
    event_date_gregorian TEXT,
    event_date_hijri TEXT,
    event_time TEXT,
    location TEXT,
    budget REAL DEFAULT 0,
    status TEXT DEFAULT 'Planning',        -- Planning/Confirmed/Completed/Cancelled
    description TEXT,
    created_by TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS event_tasks (
    task_id TEXT PRIMARY KEY,
    event_id TEXT NOT NULL,
    task_name TEXT NOT NULL,
    assigned_to TEXT,
    due_date TEXT,
    priority TEXT DEFAULT 'Medium',        -- Low/Medium/High/Urgent
    status TEXT DEFAULT 'Pending',         -- Pending/In Progress/Completed
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES islamic_events(event_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS community_mails (
    mail_id       TEXT PRIMARY KEY,
    sender_name   TEXT NOT NULL,
    sender_phone  TEXT,
    sender_email  TEXT,
    subject       TEXT NOT NULL,
    message       TEXT NOT NULL,
    submitted_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    status        TEXT DEFAULT 'Pending',   -- Pending / Sent / Failed
    sent_at       DATETIME,
    sync_queued   INTEGER DEFAULT 0         -- 1 = queued for cloud relay
);

CREATE TABLE IF NOT EXISTS role_permissions (
    perm_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT NOT NULL,
    module TEXT NOT NULL,
    can_view BOOLEAN DEFAULT 0,
    can_create BOOLEAN DEFAULT 1,
    can_edit BOOLEAN DEFAULT 1,
    can_delete BOOLEAN DEFAULT 0,
    UNIQUE(role_name, module)
);

CREATE TABLE IF NOT EXISTS oauth_tokens (
    provider TEXT DEFAULT 'google',
    email TEXT,
    access_token TEXT,
    refresh_token TEXT,
    expires_at DATETIME,
    PRIMARY KEY (provider)
);

CREATE TABLE IF NOT EXISTS volunteers (
    volunteer_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    role TEXT,
    skills TEXT,
    availability TEXT,
    status TEXT DEFAULT 'Active',
    notes TEXT,
    joined_date TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS facility_bookings (
    booking_id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    facility TEXT NOT NULL,
    requester_name TEXT NOT NULL,
    requester_contact TEXT,
    booking_date TEXT,
    start_time TEXT,
    end_time TEXT,
    purpose TEXT,
    attendees INTEGER DEFAULT 0,
    status TEXT DEFAULT 'Pending',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (branch_id) REFERENCES masjid_branches(branch_id) ON DELETE CASCADE
);
"""


class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._init_db()
        return cls._instance

    def _get_connection(self):
        # Create data dir if not exists
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        # Enable foreign keys for SQLite
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self):
        conn = self._get_connection()
        try:
            conn.executescript(SCHEMA)

            cursor = conn.cursor()
            self._ensure_schema_updates(cursor)

            # Seed default roles if empty
            cursor.execute("SELECT COUNT(*) FROM roles")
            if cursor.fetchone()[0] == 0:
                roles = [('System Admin',), ('Imam',), ('Finance Officer',),
                         ('Teacher',), ('Volunteer',), ('Member',)]
                cursor.executemany(
                    "INSERT INTO roles (role_name) VALUES (?)", roles)

            # Seed branch if empty
            cursor.execute("SELECT COUNT(*) FROM masjid_branches")
            if cursor.fetchone()[0] == 0:
                branch_id = str(uuid.uuid4())
                cursor.execute(
                    "INSERT INTO masjid_branches (branch_id, name, location) VALUES (?, ?, ?)",
                    (branch_id, "Qalam Main Branch", "HQ")
                )
            else:
                cursor.execute("SELECT branch_id FROM masjid_branches LIMIT 1")
                branch_id = cursor.fetchone()[0]

            # Seed demo users
            cursor.execute("SELECT role_id, role_name FROM roles")
            roles_map = {row['role_name']: row['role_id']
                         for row in cursor.fetchall()}

            def add_demo_user(first_name, last_name, email, password, role_name, username=None):
                cursor.execute(
                    "SELECT COUNT(*) FROM users WHERE email = ?",
                    (email,)
                )
                if cursor.fetchone()[0] > 0:
                    return
                user_id = str(uuid.uuid4())
                cursor.execute(
                    "INSERT INTO users (user_id, branch_id, first_name, last_name, email, password_hash, status, join_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (user_id, branch_id, first_name, last_name, email,
                     password, "Active", date.today().isoformat())
                )
                role_id = roles_map.get(role_name)
                if role_id:
                    cursor.execute(
                        "INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)",
                        (user_id, role_id)
                    )

            add_demo_user("Admin", "User", "admin@qalam.local",
                          "admin123", "System Admin")
            add_demo_user("Imam", "User", "imam@qalam.local",
                          "imam123", "Imam")
            add_demo_user("Finance", "Officer", "finance@qalam.local",
                          "finance123", "Finance Officer")
            add_demo_user("Teacher", "User", "teacher@qalam.local",
                          "teacher123", "Teacher")
            add_demo_user("Volunteer", "User",
                          "volunteer@qalam.local", "vol123", "Volunteer")
            add_demo_user("Member", "User", "member@qalam.local",
                          "member123", "Member")

            # Seed classes and students if empty
            cursor.execute("SELECT COUNT(*) FROM classes")
            if cursor.fetchone()[0] == 0:
                # Fetch branch_id since it might have been created previously
                cursor.execute("SELECT branch_id FROM masjid_branches LIMIT 1")
                branch_row = cursor.fetchone()
                active_branch = branch_row[0] if branch_row else str(
                    uuid.uuid4())

                c1 = str(uuid.uuid4())
                c2 = str(uuid.uuid4())
                cursor.executemany("INSERT INTO classes (class_id, branch_id, class_name) VALUES (?, ?, ?)", [
                    (c1, active_branch, "Class 3B"),
                    (c2, active_branch, "Hifz 1")
                ])

                cursor.execute("SELECT COUNT(*) FROM students")
                if cursor.fetchone()[0] == 0:
                    cursor.executemany(
                        "INSERT INTO students (student_id, branch_id, first_name, last_name, age, class_id, hifz_progress, attendance_pct, enrollment_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", [
                            ("S001", active_branch, "Sara", "Ahmed",
                             9, c1, 85, 96, date.today().isoformat()),
                            ("S002", active_branch, "Yousef", "Ali",
                             12, c2, 45, 90, date.today().isoformat()),
                            ("S003", active_branch, "Hamza", "Kareem",
                             10, c1, 60, 98, date.today().isoformat()),
                            ("S004", active_branch, "Hamza", "Kareem",
                             10, c2, 60, 98, date.today().isoformat()),
                            ("S005", active_branch, "Zainab", "Rashid",
                             14, c2, 92, 95, date.today().isoformat())
                        ]
                    )

            conn.commit()

            # Seed default finance categories if empty
            cursor.execute("SELECT COUNT(*) FROM finance_categories")
            if cursor.fetchone()[0] == 0:
                cursor.execute("SELECT branch_id FROM masjid_branches LIMIT 1")
                br = cursor.fetchone()
                bid = br[0] if br else branch_id
                income_cats = ["Donations", "Rental Income", "Event Income", "Book Sales", "Course Fees"]
                expense_cats = ["Electricity", "Water", "Gas", "Salaries", "Maintenance", "Printing", "Welfare", "Transport"]
                for cat in income_cats:
                    cursor.execute(
                        "INSERT INTO finance_categories (category_id, branch_id, name, category_type, is_default) VALUES (?, ?, ?, ?, ?)",
                        (str(uuid.uuid4()), bid, cat, "Income", 1)
                    )
                for cat in expense_cats:
                    cursor.execute(
                        "INSERT INTO finance_categories (category_id, branch_id, name, category_type, is_default) VALUES (?, ?, ?, ?, ?)",
                        (str(uuid.uuid4()), bid, cat, "Expense", 1)
                    )
            conn.commit()

            # Seed default role permissions if empty
            cursor.execute("SELECT COUNT(*) FROM role_permissions")
            if cursor.fetchone()[0] == 0:
                ALL_MODULES = ["dashboard", "members", "students", "teachers", "families", "attendance", "marklist", "finance", "welfare", "calendar", "jumuah", "tarawih", "communication", "reports", "settings"]
                DEFAULT_PERMS = {
                    "System Admin": ALL_MODULES,
                    "Admin": ALL_MODULES,
                    "Imam": ["dashboard", "attendance", "marklist", "calendar", "jumuah", "tarawih", "communication", "settings"],
                    "Finance Officer": ["dashboard", "finance", "reports", "welfare", "communication", "settings"],
                    "Teacher": ["dashboard", "students", "teachers", "attendance", "marklist", "communication"],
                    "Volunteer": ["dashboard", "members", "welfare", "calendar", "communication"],
                    "Member": ["dashboard", "calendar", "communication"],
                }
                # Roles that get full CRUD on communication
                COMM_FULL_CRUD = {"System Admin", "Admin"}
                seed_data = []
                for rname, mods in DEFAULT_PERMS.items():
                    for mod in ALL_MODULES:
                        can_view = 1 if mod in mods else 0
                        is_sysadmin = rname in ["System Admin", "Admin"]
                        if mod == "communication" and can_view:
                            if rname in COMM_FULL_CRUD:
                                seed_data.append((rname, mod, 1, 1, 1, 1))
                            else:
                                # All other roles: view + create only
                                seed_data.append((rname, mod, 1, 1, 0, 0))
                        else:
                            seed_data.append((rname, mod, can_view, 1 if can_view else 0, 1 if can_view else 0, 1 if is_sysadmin else 0))
                cursor.executemany("INSERT INTO role_permissions (role_name, module, can_view, can_create, can_edit, can_delete) VALUES (?, ?, ?, ?, ?, ?)", seed_data)
                
            conn.commit()
        finally:
            conn.close()

    def _ensure_schema_updates(self, cursor):
        def _ensure_columns(table, columns):
            cursor.execute(f"PRAGMA table_info({table})")
            existing = [row['name'] for row in cursor.fetchall()]
            for column in columns:
                name = column.split()[0]
                if name not in existing:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column}")

        _ensure_columns("users", [
            "registration_number TEXT",
            "date_of_birth TEXT",
            "age INTEGER",
            "gender TEXT",
            "alternate_phone TEXT",
            "blood_group TEXT",
            "emergency_contact TEXT",
            "medical_notes TEXT",
            "join_date TEXT",
            "status TEXT DEFAULT 'Active'"
        ])

        _ensure_columns("students", [
            "date_of_birth TEXT",
            "gender TEXT",
            "family_id TEXT",
            "parent_guardian TEXT",
            "parent_phone TEXT",
            "quran_progress TEXT",
            "special_needs TEXT",
            "current_juz_number INTEGER",
            "juz_start_date TEXT",
            "juz_completion_date TEXT",
            "memorized_surahs TEXT",
            "memorized_juz TEXT",
            "memorization_percentage REAL",
            "tajweed_level TEXT",
            "arabic_reading_level TEXT",
            "islamic_studies_topic TEXT",
            "special_achievements TEXT",
            "teacher_notes TEXT",
            "hifz_checkbox_data TEXT"
        ])

        _ensure_columns("households", [
            "registration_date DATETIME DEFAULT CURRENT_TIMESTAMP"
        ])

        _ensure_columns("attendance_records", [
            "check_in_time TEXT"
        ])

        _ensure_columns("classes", [
            "teacher_id TEXT"
        ])
        
        # Drop class_schedules table if it exists
        cursor.execute("DROP TABLE IF EXISTS class_schedules")

        # Donations table — add new columns for enhanced tracking
        _ensure_columns("donations", [
            "donation_type TEXT DEFAULT 'Sadaqah'",
            "donor_name TEXT DEFAULT 'Anonymous'",
            "notes TEXT",
            "family_id TEXT",
        ])

        # ── Community Mails — create table if not present (existing DB migration) ──
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS community_mails (
                mail_id       TEXT PRIMARY KEY,
                sender_name   TEXT NOT NULL,
                sender_phone  TEXT,
                sender_email  TEXT,
                subject       TEXT NOT NULL,
                message       TEXT NOT NULL,
                submitted_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                status        TEXT DEFAULT 'Pending',
                sent_at       DATETIME,
                sync_queued   INTEGER DEFAULT 0
            )
        """)

        # ── communication permissions — INSERT OR IGNORE for existing installs ──
        _comm_roles = [
            ("System Admin", "communication", 1, 1, 1, 1),
            ("Admin",        "communication", 1, 1, 1, 1),
            ("Imam",         "communication", 1, 1, 0, 0),
            ("Finance Officer", "communication", 1, 1, 0, 0),
            ("Teacher",      "communication", 1, 1, 0, 0),
            ("Volunteer",    "communication", 1, 1, 0, 0),
            ("Member",       "communication", 1, 1, 0, 0),
        ]
        cursor.executemany(
            "INSERT OR IGNORE INTO role_permissions "
            "(role_name, module, can_view, can_create, can_edit, can_delete) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            _comm_roles
        )

        # ── OAuth tokens table — create if not present (existing DB migration) ──
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS oauth_tokens (
                provider TEXT DEFAULT 'google',
                email TEXT,
                access_token TEXT,
                refresh_token TEXT,
                expires_at DATETIME,
                PRIMARY KEY (provider)
            )
        """)

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor
        except sqlite3.IntegrityError as e:
            if conn:
                conn.rollback()
            raise DatabaseError(f"Database Integrity Violation: {e}")
        except sqlite3.OperationalError as e:
            if conn:
                conn.rollback()
            raise DatabaseError(f"Database Operation Failed: {e}")
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            raise DatabaseError(f"SQLite database error: {e}")
        except Exception as e:
            if conn:
                conn.rollback()
            raise DatabaseError(f"Unexpected database error: {e}")
        finally:
            if conn:
                conn.close()

    def fetchall(self, query: str, params: tuple = ()) -> List[dict]:
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Database Fetch Failure: {e}")
        except Exception as e:
            raise DatabaseError(f"Unexpected fetch error: {e}")
        finally:
            if conn:
                conn.close()

    def fetchone(self, query: str, params: tuple = ()) -> dict | None:
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            raise DatabaseError(f"Database Query Failure: {e}")
        except Exception as e:
            raise DatabaseError(f"Unexpected query error: {e}")
        finally:
            if conn:
                conn.close()
