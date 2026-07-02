from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.controllers.student_controller import StudentController
from src.controllers.member_controller import MemberController
from src.controllers.finance_controller import FinanceController
from src.controllers.family_controller import FamilyController
from src.controllers.auth_controller import AuthController
from pydantic import BaseModel

app = FastAPI(title="Qalam-Al-Masjid API", description="API for Masjid Management")

# Configure CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LoginRequest(BaseModel):
    username: str
    password: str

@app.get("/")
def read_root():
    return {"message": "Welcome to Qalam-Al-Masjid API"}

@app.get("/students")
def get_students():
    return StudentController.get_all_students()

@app.get("/students/{student_id}")
def get_student(student_id: str):
    return StudentController.get_student_by_id(student_id)

@app.get("/members")
def get_members():
    return MemberController.get_all_members()

@app.get("/finance")
def get_finance():
    return FinanceController.get_dashboard_data()

@app.get("/families")
def get_families():
    return FamilyController.get_all_families()

from src.controllers.teacher_controller import TeacherController
from src.controllers.class_controller import ClassController
from src.controllers.marklist_controller import MarklistController

@app.get("/teachers")
def get_teachers():
    return TeacherController.get_all_teachers()

@app.get("/classes")
def get_classes():
    return ClassController.get_classes()

@app.get("/marklists")
def get_marklists():
    return MarklistController.get_all_marklists()

@app.post("/login")
def login(req: LoginRequest):
    user = AuthController.authenticate(req.username, req.password)
    if user:
        return {"status": "success", "user": user}
    return {"status": "error", "message": "Invalid username or password."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
