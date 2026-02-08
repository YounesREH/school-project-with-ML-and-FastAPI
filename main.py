from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import sqlite3

app = FastAPI(title="School Management System")

# -----------------------
# Templates & Static
# -----------------------
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# -----------------------
# Database helper
# -----------------------
def get_db():
    return sqlite3.connect("school.db")

# =======================
# HOME – اختيار السنة
# =======================
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("years.html", {"request": request})

# =======================
# عرض الطلاب حسب السنة
# =======================
@app.get("/students/{grade}", response_class=HTMLResponse)
def students_by_grade(request: Request, grade: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name FROM students WHERE grade = ?",
        (grade,)
    )
    students = cursor.fetchall()
    conn.close()

    return templates.TemplateResponse(
        "students.html",
        {
            "request": request,
            "students": students,
            "grade": grade
        }
    )

# =======================
# إضافة طالب
# =======================
@app.get("/add-student", response_class=HTMLResponse)
def add_student_page(request: Request):
    return templates.TemplateResponse(
        "add_student.html",
        {"request": request}
    )

@app.post("/add-student")
def add_student(
    name: str = Form(...),
    age: int = Form(...),
    grade: int = Form(...)
):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
        (name, age, grade)
    )
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)

# =======================
# إضافة العلامات
# =======================
@app.get("/add-grades/{student_id}", response_class=HTMLResponse)
def add_grades_page(request: Request, student_id: int):
    return templates.TemplateResponse(
        "add_grades.html",
        {
            "request": request,
            "student_id": student_id
        }
    )

@app.post("/students/{student_id}/grades")
def add_grades(
    student_id: int,
    arabic: float = Form(...),
    french: float = Form(...),
    english: float = Form(...),
    math: float = Form(...),
    physics: float = Form(...),
    islamic: float = Form(...),
    science: float = Form(...)
):
    average = (
        arabic + french + english +
        math + physics + islamic + science
    ) / 7

    result = "ناجح" if average >= 10 else "راسب"

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO grades
        (student_id, arabic, french, english, math, physics, islamic, science, average, result)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        student_id,
        arabic, french, english,
        math, physics, islamic,
        science, average, result
    ))

    conn.commit()
    conn.close()

    return RedirectResponse("/", status_code=303)

# =======================
# صفحة تفاصيل طالب
# =======================
@app.get("/student/{student_id}", response_class=HTMLResponse)
def student_details(request: Request, student_id: int):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.name, s.age, s.grade,
               g.arabic, g.french, g.english,
               g.math, g.physics, g.islamic, g.science,
               g.average, g.result
        FROM students s
        LEFT JOIN grades g ON s.id = g.student_id
        WHERE s.id = ?
    """, (student_id,))

    student = cursor.fetchone()
    conn.close()

    if not student:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")

    return templates.TemplateResponse(
        "student_details.html",
        {
            "request": request,
            "student": student
        }
    )

# =======================
# حذف طالب
# =======================
@app.get("/delete/{student_id}")
def delete_student(student_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    cursor.execute("DELETE FROM grades WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()
    return RedirectResponse("/", status_code=303)

@app.get("/results", response_class=HTMLResponse)
def all_results(request: Request):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.id, s.name, s.grade,
        g.average, g.result
        FROM students s
        JOIN grades g ON s.id = g.student_id
        ORDER BY g.average DESC
    """)

    results = cursor.fetchall()
    conn.close()

    return templates.TemplateResponse(
        "results.html",
        {
            "request": request,
            "results": results
        }
    )

# صفحة إدخال بيانات التوقع
@app.get("/predict", response_class=HTMLResponse)
def predict_page(request: Request):
    return templates.TemplateResponse("predict.html", {"request": request})


import joblib
import numpy as np

# تحميل النموذج عند بدء التشغيل
dt_model = joblib.load("dt_model.pkl")

@app.post("/predict", response_class=HTMLResponse)
def predict(request: Request,
            arabic: float = Form(...),
            french: float = Form(...),
            english: float = Form(...),
            math: float = Form(...),
            physics: float = Form(...),
            islamic: float = Form(...),
            science: float = Form(...)):
    
    features = np.array([[arabic, french, english, math, physics, islamic, science]])
    prediction = dt_model.predict(features)[0]
    result_text = "ناجح" if prediction == 1 else " راسب"

    return templates.TemplateResponse("predict_result.html",
                                      {"request": request,
                                       "result": result_text,
                                       "arabic": arabic,
                                       "french": french,
                                       "english": english,
                                       "math": math,
                                       "physics": physics,
                                       "islamic": islamic,
                                       "science": science})
