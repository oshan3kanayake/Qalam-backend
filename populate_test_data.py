import os
import sys
import uuid
import random
from datetime import date, datetime, timedelta

# Add the Qalam directory to the path so we can import src modules
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Qalam'))

from src.database.local_db import DatabaseManager

def populate_test_data():
    db = DatabaseManager()
    conn = db._get_connection()
    cursor = conn.cursor()
    
    print("Starting database population...")

    # Get branch
    cursor.execute("SELECT branch_id FROM masjid_branches LIMIT 1")
    branch_row = cursor.fetchone()
    if not branch_row:
        print("No branch found. Initialize DB first.")
        return
    branch_id = branch_row[0]

    # Get roles
    cursor.execute("SELECT role_id, role_name FROM roles")
    roles = {r['role_name']: r['role_id'] for r in cursor.fetchall()}

    # 1. Users & Teachers
    print("Populating users and teachers...")
    new_users = []
    user_roles = []
    teachers = []
    for i in range(1, 6):
        uid = str(uuid.uuid4())
        first_name = random.choice(["Ahmed", "Mohamed", "Omar", "Ali", "Hassan"])
        last_name = random.choice(["Abdullah", "Rahman", "Malik", "Ibrahim", "Khan"])
        email = f"testuser{i}@qalam.local"
        
        # User
        new_users.append((
            uid, branch_id, first_name, last_name, email, "password123", "Active", 
            date.today().isoformat(), f"07{random.randint(10000000, 99999999)}", "Male"
        ))
        
        # Give them 'Teacher' role
        if i <= 3:
            user_roles.append((uid, roles.get('Teacher')))
            teachers.append((
                uid, branch_id, f"REG-T{i:03}", first_name, last_name, "Quran Teacher", 
                date.today().isoformat(), random.choice(["Male", "Female"]), "Active"
            ))
        else:
            user_roles.append((uid, roles.get('Member')))

    cursor.executemany(
        "INSERT OR IGNORE INTO users (user_id, branch_id, first_name, last_name, email, password_hash, status, join_date, contact_no, gender) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        new_users
    )
    cursor.executemany("INSERT OR IGNORE INTO user_roles (user_id, role_id) VALUES (?, ?)", user_roles)
    cursor.executemany(
        "INSERT OR IGNORE INTO teacher_profiles (teacher_id, branch_id, registration_number, first_name, last_name, position, appointment_date, gender, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        teachers
    )

    # 2. Classes & Schedules
    print("Populating classes and schedules...")
    classes = [
        (str(uuid.uuid4()), branch_id, "Islamic Studies 101"),
        (str(uuid.uuid4()), branch_id, "Advanced Tajweed")
    ]
    cursor.executemany("INSERT OR IGNORE INTO classes (class_id, branch_id, class_name) VALUES (?, ?, ?)", classes)

    teacher_ids = [t[0] for t in teachers]
    schedules = []
    for cls in classes:
        schedules.append((
            str(uuid.uuid4()), branch_id, cls[0], str(uuid.uuid4())[:8], f"{cls[2]} Morning",
            "Monday, Wednesday", "09:00", "11:00", random.choice(teacher_ids), "Room A"
        ))
    cursor.executemany(
        "INSERT OR IGNORE INTO class_schedules (schedule_id, branch_id, class_id, schedule_token, name, days, start_time, end_time, teacher_id, room) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        schedules
    )

    # 3. Households & Family Members
    print("Populating households...")
    households = []
    family_members = []
    areas = ["North", "South", "East", "West", "Central"]
    for i in range(1, 11):
        hid = str(uuid.uuid4())
        h_name = f"Family {random.choice(['Smith', 'Khan', 'Ahmed', 'Ali', 'Hassan', 'Patel'])} - {i}"
        head = f"{random.choice(['Omar', 'Zaid', 'Tariq', 'Bilal'])} {h_name.split(' ')[1]}"
        households.append((
            hid, branch_id, h_name, head, f"{random.randint(1, 999)} Main St", random.choice(areas),
            f"07{random.randint(10000000, 99999999)}", random.randint(2, 6)
        ))
        
        # Add head member
        family_members.append((
            str(uuid.uuid4()), hid, head.split()[0], head.split()[1], "Head", 0
        ))
        # Add child member
        family_members.append((
            str(uuid.uuid4()), hid, f"Child{i}", head.split()[1], "Child", 1
        ))

    cursor.executemany(
        "INSERT OR IGNORE INTO households (household_id, branch_id, household_name, head_of_household, address, area, phone, member_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        households
    )
    cursor.executemany(
        "INSERT OR IGNORE INTO family_members (member_id, household_id, first_name, last_name, relationship, is_student) VALUES (?, ?, ?, ?, ?, ?)",
        family_members
    )

    # 4. Students & Attendance
    print("Populating students and attendance...")
    students = []
    student_ids = []
    for i in range(1, 16):
        sid = str(uuid.uuid4())
        student_ids.append(sid)
        hid = random.choice(households)[0]
        cid = random.choice(classes)[0]
        students.append((
            sid, branch_id, f"TestStudent{i}", "Test", random.randint(6, 18), "Male", hid,
            "Test Parent", cid, random.randint(0, 100)
        ))
    cursor.executemany(
        "INSERT OR IGNORE INTO students (student_id, branch_id, first_name, last_name, age, gender, family_id, parent_guardian, class_id, hifz_progress) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        students
    )

    attendance = []
    for sid in student_ids:
        # Give 3 days of attendance
        for d in range(3):
            att_date = (date.today() - timedelta(days=d)).isoformat()
            attendance.append((
                str(uuid.uuid4()), branch_id, sid, random.choice(classes)[0], random.choice(teacher_ids),
                att_date, random.choice(["Present", "Present", "Absent", "Late"])
            ))
    cursor.executemany(
        "INSERT OR IGNORE INTO attendance_records (attendance_id, branch_id, student_id, class_id, teacher_id, attendance_date, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        attendance
    )

    # 5. Marklists
    print("Populating marklists...")
    mid = str(uuid.uuid4())
    cursor.execute(
        "INSERT OR IGNORE INTO marklists (marklist_id, branch_id, title, item_type, distribution_type, target_group) VALUES (?, ?, ?, ?, ?, ?)",
        (mid, branch_id, "Ramadan Food Packs 2026", "Food Pack", "Per Family", "All Families")
    )
    m_records = []
    for h in households[:5]: # Give to half
        m_records.append((
            str(uuid.uuid4()), mid, h[0], "household", "Admin", datetime.now().isoformat(), "Received"
        ))
    cursor.executemany(
        "INSERT OR IGNORE INTO marklist_records (record_id, marklist_id, target_id, target_type, received_by, received_at, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        m_records
    )

    # 6. Finance (Transactions, Donations, Assets)
    print("Populating finance records...")
    cursor.execute("SELECT category_id FROM finance_categories WHERE category_type = 'Income' LIMIT 1")
    inc_cat = cursor.fetchone()[0]
    cursor.execute("SELECT category_id FROM finance_categories WHERE category_type = 'Expense' LIMIT 1")
    exp_cat = cursor.fetchone()[0]
    
    txns = []
    for _ in range(10):
        txns.append((
            str(uuid.uuid4()), branch_id, "Income", inc_cat, random.uniform(100, 1000), "Test Income",
            (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
        ))
        txns.append((
            str(uuid.uuid4()), branch_id, "Expense", exp_cat, random.uniform(50, 500), "Test Expense",
            (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
        ))
    cursor.executemany(
        "INSERT OR IGNORE INTO financial_transactions (transaction_id, branch_id, transaction_type, category, amount, description, transaction_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
        txns
    )

    donations = []
    for _ in range(5):
        donations.append((
            str(uuid.uuid4()), branch_id, random.choice(new_users)[0], random.uniform(50, 500),
            random.choice(["Cash", "Card", "Transfer"]), "Sadaqah", random.choice(households)[0]
        ))
    cursor.executemany(
        "INSERT OR IGNORE INTO donations (donation_id, branch_id, user_id, amount, payment_method, donation_type, family_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
        donations
    )

    assets = [(
        str(uuid.uuid4()), branch_id, "Masjid Projector", "Equipment", date.today().isoformat(), 
        500.0, 450.0
    )]
    cursor.executemany("INSERT OR IGNORE INTO assets (asset_id, branch_id, asset_name, category, purchase_date, purchase_price, current_value) VALUES (?, ?, ?, ?, ?, ?, ?)", assets)
    
    liabilities = [(
        str(uuid.uuid4()), branch_id, "Utility Bill - March", "City Corp", 200.0, 200.0, 
        (date.today() + timedelta(days=15)).isoformat()
    )]
    cursor.executemany("INSERT OR IGNORE INTO liabilities (liability_id, branch_id, liability_name, creditor, amount_owed, monthly_payment, due_date) VALUES (?, ?, ?, ?, ?, ?, ?)", liabilities)

    # 7. Welfare
    print("Populating welfare...")
    w_apps = [(
        str(uuid.uuid4()), branch_id, "Poor Member", random.choice(households)[0], "Food",
        150.0, 100.0, "Approved", "Need assistance for Ramadan"
    )]
    cursor.executemany("INSERT OR IGNORE INTO welfare_applications (application_id, branch_id, applicant_name, family_id, reason, amount_requested, amount_disbursed, status, review_notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", w_apps)
    
    janazah = [(
        str(uuid.uuid4()), branch_id, "Deceased Brother", date.today().isoformat(), "10:00 AM", 65,
        "Male", "Qalam Cemetery", "Imam Ahmed"
    )]
    cursor.executemany("INSERT OR IGNORE INTO janazah_records (janazah_id, branch_id, deceased_name, date_of_death, time_of_death, age, gender, burial_location, imam) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", janazah)

    marriage = [(
        str(uuid.uuid4()), branch_id, "John Doe", "Jane Doe", date.today().isoformat(), "Main Hall", "Imam Ahmed"
    )]
    cursor.executemany("INSERT OR IGNORE INTO marriage_records (marriage_id, branch_id, groom_name, bride_name, marriage_date, venue, imam_qadi) VALUES (?, ?, ?, ?, ?, ?, ?)", marriage)

    # 8. Events & Tarawih & Jumuah
    print("Populating events...")
    events = [(
        str(uuid.uuid4()), branch_id, "Community Iftar", (date.today() + timedelta(days=5)).isoformat(),
        "18:00", "Main Hall", 500.0, "Confirmed"
    )]
    cursor.executemany("INSERT OR IGNORE INTO islamic_events (event_id, branch_id, event_name, event_date_gregorian, event_time, location, budget, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", events)

    jumuah = [(
        str(uuid.uuid4()), branch_id, date.today().isoformat(), "Imam Ahmed", "Patience", "English", 250
    )]
    cursor.executemany("INSERT OR IGNORE INTO jumuah_records (record_id, branch_id, date, imam_name, khutbah_topic, khutbah_language, attendance_count) VALUES (?, ?, ?, ?, ?, ?, ?)", jumuah)

    tarawih = [(
        str(uuid.uuid4()), branch_id, date.today().isoformat(), 1, 150, 100, 30, 20, 1, "Imam Ahmed"
    )]
    cursor.executemany("INSERT OR IGNORE INTO tarawih_records (record_id, branch_id, date, night_number, total_attendees, men_count, women_count, children_count, juz_recited, imam_name) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", tarawih)

    conn.commit()
    conn.close()
    print("Database population complete!")

if __name__ == "__main__":
    populate_test_data()
