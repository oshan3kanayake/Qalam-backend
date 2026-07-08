from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from src.controllers.student_controller import StudentController
from src.controllers.member_controller import MemberController
from src.controllers.finance_controller import FinanceController
from src.controllers.family_controller import FamilyController
from src.controllers.auth_controller import AuthController
from src.controllers.teacher_controller import TeacherController
from src.controllers.class_controller import ClassController
from src.controllers.marklist_controller import MarklistController
from src.controllers.welfare_controller import WelfareController
from src.controllers.settings_controller import SettingsController
from src.controllers.prayer_time_controller import PrayerTimeController
from src.controllers.event_controller import EventController
from src.controllers.attendance_controller import AttendanceController
from src.controllers.volunteer_controller import VolunteerController
from src.controllers.booking_controller import BookingController
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="Qalam-Al-Masjid API", description="API for Masjid Management")

# Configure CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Pydantic Models ───────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str

class StudentData(BaseModel):
    name: str
    dob: str
    gender: str
    parent: str
    contact: str
    family_id: Optional[str] = ""
    level: Optional[str] = "Beginner"

class MemberData(BaseModel):
    name: str
    email: Optional[str] = ""
    phone: Optional[str] = ""
    gender: Optional[str] = "Male"
    membership_type: Optional[str] = "Regular"
    status: Optional[str] = "Active"

class AttendanceData(BaseModel):
    class_id: str
    attendance_date: str
    teacher_id: Optional[str] = ""
    recorded_by: Optional[str] = "admin"
    attendance_data: list

# ── Root ──────────────────────────────────────────────────────────
@app.get("/")
def read_root():
    return {"message": "Welcome to Qalam-Al-Masjid API"}

# ── Students CRUD ─────────────────────────────────────────────────
@app.get("/students")
def get_students():
    return StudentController.get_all_students()

@app.get("/students/{student_id}")
def get_student(student_id: str):
    return StudentController.get_student_by_id(student_id)

@app.post("/students")
def add_student(data: dict = Body(...)):
    try:
        result = StudentController.add_student(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/students/{student_id}")
def update_student(student_id: str, data: dict = Body(...)):
    try:
        data["id"] = student_id
        result = StudentController.update_student(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Members CRUD ──────────────────────────────────────────────────
@app.get("/members")
def get_members():
    return MemberController.get_all_members()

@app.get("/members/{member_id}")
def get_member(member_id: str):
    try:
        return MemberController.get_member_by_id(member_id)
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/members")
def add_member(data: dict = Body(...)):
    try:
        result = MemberController.add_member(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/members/{member_id}")
def update_member(member_id: str, data: dict = Body(...)):
    try:
        data["id"] = member_id
        result = MemberController.update_member(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Dashboard & Finance ───────────────────────────────────────────
@app.get("/dashboard")
def get_dashboard():
    # We will build a quick aggregation here
    from src.database.local_db import DatabaseManager
    db = DatabaseManager()
    
    students_row = db.fetchone("SELECT COUNT(*) as c FROM students")
    students = students_row['c'] if students_row else 0
    members_row = db.fetchone("SELECT COUNT(*) as c FROM users")
    members = members_row['c'] if members_row else 0
    events_row = db.fetchone("SELECT COUNT(*) as c FROM islamic_events WHERE status = 'Planning'")
    events = events_row['c'] if events_row else 0

    finance_total = "Rs. 0"
    try:
        finance = FinanceController.get_dashboard_data()
        kpis = finance.get("kpis", []) if isinstance(finance, dict) else []
        if kpis and len(kpis[0]) > 1:
            finance_total = kpis[0][1]
    except Exception:
        finance_total = "Rs. 0"
    
    return {
        "students": students,
        "members": members,
        "upcoming_events": events,
        "finance_total": finance_total
    }

@app.get("/finance")
def get_finance():
    return FinanceController.get_dashboard_data()

# ── Families CRUD ─────────────────────────────────────────────────
@app.get("/families")
def get_families():
    return FamilyController.get_all_families()

@app.post("/families")
def add_family(data: dict = Body(...)):
    try:
        result = FamilyController.add_family(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/families/{family_id}")
def update_family(family_id: str, data: dict = Body(...)):
    try:
        data["family_id"] = family_id
        result = FamilyController.update_family(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Teachers CRUD ─────────────────────────────────────────────────
@app.get("/teachers")
def get_teachers():
    return TeacherController.get_all_teachers()

@app.get("/teachers/{teacher_id}")
def get_teacher(teacher_id: str):
    try:
        return TeacherController.get_teacher_by_id(teacher_id)
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/teachers")
def add_teacher(data: dict = Body(...)):
    try:
        result = TeacherController.add_teacher(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/teachers/{teacher_id}")
def update_teacher(teacher_id: str, data: dict = Body(...)):
    try:
        data["id"] = teacher_id
        result = TeacherController.update_teacher(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Classes CRUD ──────────────────────────────────────────────────
@app.get("/classes")
def get_classes():
    return ClassController.get_classes()

@app.get("/classes/names")
def get_class_names():
    return ClassController.get_class_names()

@app.post("/classes")
def add_class(data: dict = Body(...)):
    try:
        result = ClassController.add_class(data.get("class_name", ""), data.get("teacher_id"))
        return {"status": "success", "class_id": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Marklists ─────────────────────────────────────────────────────
@app.get("/marklists")
def get_marklists():
    return MarklistController.get_all_marklists()

@app.post("/marklists")
def add_marklist(data: dict = Body(...)):
    try:
        result = MarklistController.add_marklist(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Attendance ────────────────────────────────────────────────────
@app.get("/attendance/classes")
def get_attendance_classes():
    return AttendanceController.get_classes()

@app.get("/attendance/students/{class_id}")
def get_attendance_students(class_id: str):
    return AttendanceController.get_students_for_class(class_id)

@app.get("/attendance/{class_id}/{date}")
def get_attendance_for_date(class_id: str, date: str):
    return AttendanceController.get_attendance_for_date(class_id, date)

@app.post("/attendance")
def save_attendance(data: AttendanceData):
    try:
        result = AttendanceController.save_attendance(
            data.class_id, data.attendance_date, data.teacher_id, data.recorded_by, data.attendance_data
        )
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Events ────────────────────────────────────────────────────────
@app.get("/events")
def get_events():
    return EventController.get_events()

@app.post("/events")
def add_event(data: dict = Body(...)):
    try:
        result = EventController.add_event(
            name=data.get("name", ""),
            date_greg=data.get("date_greg", ""),
            date_hijri=data.get("date_hijri", ""),
            time=data.get("time", ""),
            location=data.get("location", ""),
            budget=data.get("budget", 0),
            status=data.get("status", "Planning"),
            description=data.get("description", ""),
            created_by=data.get("created_by", ""),
        )
        return {"status": "success", "event_id": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/events/{event_id}")
def delete_event(event_id: str):
    try:
        EventController.delete_event(event_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Auth ──────────────────────────────────────────────────────────
# ── Volunteers CRUD ──────────────────────────────────
@app.get("/volunteers")
def get_volunteers():
    return VolunteerController.get_all_volunteers()

@app.get("/volunteers/{volunteer_id}")
def get_volunteer(volunteer_id: str):
    try:
        return VolunteerController.get_volunteer_by_id(volunteer_id)
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/volunteers")
def add_volunteer(data: dict = Body(...)):
    try:
        result = VolunteerController.add_volunteer(data)
        return {"status": "success", "volunteer_id": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/volunteers/{volunteer_id}")
def update_volunteer(volunteer_id: str, data: dict = Body(...)):
    try:
        data["id"] = volunteer_id
        result = VolunteerController.update_volunteer(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(volunteer_id: str):
    try:
        VolunteerController.delete_volunteer(volunteer_id)
        return {"status": "success"}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Facility Bookings CRUD ────────────────────────────
@app.get("/bookings")
def get_bookings():
    return BookingController.get_all_bookings()

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str):
    try:
        return BookingController.get_booking_by_id(booking_id)
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/bookings")
def add_booking(data: dict = Body(...)):
    try:
        result = BookingController.add_booking(data)
        return {"status": "success", "booking_id": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/bookings/{booking_id}")
def update_booking(booking_id: str, data: dict = Body(...)):
    try:
        data["id"] = booking_id
        result = BookingController.update_booking(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/bookings/{booking_id}")
def delete_booking(booking_id: str):
    try:
        BookingController.delete_booking(booking_id)
        return {"status": "success"}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/login")
def login(req: LoginRequest):
    try:
        user = AuthController.authenticate(req.username, req.password)
        if user:
            return {"status": "success", "user": user}
        return {"status": "error", "message": "Invalid username or password."}
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Welfare & Community Services ──────────────────────────────────
@app.get("/welfare/summary")
def get_welfare_summary():
    return WelfareController.get_welfare_summary()

@app.get("/welfare/aid")
def get_aid_applications():
    return WelfareController.get_aid_applications()

@app.post("/welfare/aid")
def add_aid_application(data: dict = Body(...)):
    try:
        result = WelfareController.add_aid_application(
            data.get("applicant_name", ""), data.get("family_id", ""),
            data.get("reason", ""), float(data.get("amount_requested", 0)),
            data.get("notes", "")
        )
        return {"status": "success", "application_id": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/welfare/aid/{application_id}")
def delete_aid_application(application_id: str):
    try:
        WelfareController.delete_aid_application(application_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/welfare/marriages")
def get_marriages():
    return WelfareController.get_marriages()

@app.post("/welfare/marriages")
def add_marriage(data: dict = Body(...)):
    try:
        result = WelfareController.add_marriage(
            data.get("groom_name", ""), data.get("groom_member_id", ""),
            data.get("bride_name", ""), data.get("bride_member_id", ""),
            data.get("marriage_date", ""), data.get("mahr", ""),
            data.get("venue", ""), data.get("imam_qadi", ""),
            data.get("services_provided", ""), data.get("notes", "")
        )
        return {"status": "success", "marriage_id": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/welfare/marriages/{marriage_id}")
def delete_marriage(marriage_id: str):
    try:
        WelfareController.delete_marriage(marriage_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/welfare/janazah")
def get_janazah():
    return WelfareController.get_janazah_records()

@app.post("/welfare/janazah")
def add_janazah(data: dict = Body(...)):
    try:
        result = WelfareController.add_janazah(
            data.get("deceased_name", ""), data.get("date_of_death", ""),
            data.get("time_of_death", ""), int(data.get("age", 0)),
            data.get("gender", ""), data.get("family_contact", ""),
            data.get("prayer_time", ""), data.get("burial_location", ""),
            data.get("imam", ""), data.get("notes", "")
        )
        return {"status": "success", "janazah_id": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/welfare/janazah/{janazah_id}")
def delete_janazah(janazah_id: str):
    try:
        WelfareController.delete_janazah(janazah_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/welfare/zakat")
def get_zakat():
    return WelfareController.get_zakat_distributions()

@app.post("/welfare/zakat")
def add_zakat_distribution(data: dict = Body(...)):
    try:
        result = WelfareController.add_zakat_distribution(
            data.get("recipient_name", ""), float(data.get("amount", 0)),
            data.get("distribution_date", ""), data.get("category", ""),
            data.get("notes", ""), data.get("recorded_by", "")
        )
        return {"status": "success", "distribution_id": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/welfare/zakat/{distribution_id}")
def delete_zakat_distribution(distribution_id: str):
    try:
        WelfareController.delete_zakat_distribution(distribution_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Settings & Admin ──────────────────────────────────────────────
@app.get("/settings")
def get_settings():
    return SettingsController.get_all_settings()

@app.put("/settings/{key}")
def update_setting(key: str, data: dict = Body(...)):
    try:
        SettingsController.set_setting(key, data.get("value", ""))
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/settings/users")
def get_all_users():
    return SettingsController.get_all_users()

@app.post("/settings/users")
def create_user(data: dict = Body(...)):
    try:
        SettingsController.create_user(
            data.get("first_name", ""), data.get("last_name", ""),
            data.get("email", ""), data.get("role_name", "Member"),
            data.get("password", "")
        )
        return {"status": "success"}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/settings/users/{user_id}")
def delete_user(user_id: str):
    try:
        SettingsController.delete_user(user_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── Prayer Times ──────────────────────────────────────────────────
@app.get("/prayer-times")
def get_prayer_times():
    try:
        return PrayerTimeController.get_today_times()
    except Exception:
        return {}

@app.put("/prayer-times")
def update_prayer_times(data: dict = Body(...)):
    try:
        result = PrayerTimeController.update_times(data)
        return {"status": "success", "result": result}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
