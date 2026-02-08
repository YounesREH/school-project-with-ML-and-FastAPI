import sqlite3
import random

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# -------------------------
# 1️⃣ إدخال 50 طالبًا
# -------------------------
# أسماء وهمية وعمر وسنة عشوائية
first_names = ["أحمد", "فاطمة", "يوسف", "سارة", "علي", "ليلى", "كريم", "مريم", "محمد", "هناء",
               "خالد", "ريم", "زينب", "عمر", "هالة", "نور", "يارا", "آدم", "رهف", "مهند",
               "سلمى", "تيمور", "عادل", "سامي", "عائشة"]
last_names = ["علي", "حسن", "محمد", "خالد", "سعيد", "مصطفى", "يوسف", "محمود", "سمير", "إبراهيم"]

students_data = []
for i in range(50):
    name = random.choice(first_names) + " " + random.choice(last_names)
    age = random.randint(14,18)
    grade = random.randint(1,4)
    students_data.append((name, age, grade))

cursor.executemany(
    "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
    students_data
)

# -------------------------
# 2️⃣ جلب IDs الجديدة
# -------------------------
cursor.execute("""
SELECT id FROM students
ORDER BY id DESC
LIMIT 50
""")
student_ids = [row[0] for row in cursor.fetchall()][::-1]

# -------------------------
# 3️⃣ إدخال العلامات عشوائيًا
# -------------------------
grades_data = []
for _ in range(50):
    # لكل مادة علامة من 5 إلى 20
    marks = [random.randint(5,20) for _ in range(7)]
    grades_data.append(marks)

for student_id, marks in zip(student_ids, grades_data):
    average = sum(marks) / 7
    result = "ناجح" if average >= 10 else "راسب"

    cursor.execute("""
        INSERT INTO grades
        (student_id, arabic, french, english, math, physics, islamic, science, average, result)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (student_id, *marks, average, result))

conn.commit()
conn.close()

print("✅ تم إدخال 50 طالبًا مع علاماتهم بنجاح")


