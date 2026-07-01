from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.controllers.student_controller import StudentController
from src.controllers.member_controller import MemberController
from src.controllers.finance_controller import FinanceController

app = FastAPI(title="Qalam-Al-Masjid API", description="API for Masjid Management")

# Configure CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
