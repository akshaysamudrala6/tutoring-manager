import sqlite3 as sq3

conn  = sq3.connect("tutoring.db")

cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

cursor.execute("""CREATE TABLE IF NOT EXISTS Students (
	student_id INTEGER PRIMARY KEY AUTOINCREMENT,
	name TEXT NOT NULL,
	grade INTEGER NOT NULL
);"""
)

cursor.execute("""CREATE TABLE IF NOT EXISTS Lessons (
	lesson_id INTEGER PRIMARY KEY AUTOINCREMENT,
	student_id INTEGER NOT NULL,
	lesson_date TEXT NOT NULL,
	duration_hours REAL NOT NULL,
	hourly_rate REAL NOT NULL,
	is_paid INTEGER NOT NULL DEFAULT 0,
	FOREIGN KEY (student_id) REFERENCES Students(student_id)
);""")

cursor.execute("""CREATE TABLE IF NOT EXISTS IncomeGen (
    income_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL,
    paid_year TEXT NOT NULL);""")

conn.commit()

conn.close()
name = "akshay"



def add_student(name, grade):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute("""INSERT INTO Students (name, grade) VALUES (?,?);""", (name, grade))
    conn.commit()
    conn.close()
def delete_allStudents():
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("DELETE FROM Students;")
    conn.commit()
    conn.close()
def delete_student(student_id):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("DELETE FROM Lessons WHERE student_id = ?;", (student_id,))
    # we are deleting lessons first since the foreign key from student is used in lessons 
    # so the child row has to be deleted first before the parent row
    cursor.execute("DELETE FROM Students WHERE student_id = ?;", (student_id,))
    conn.commit()
    conn.close()
    


student_id = 1
lesson_date = "2026-11-30"
duration_hours = 2
hourly_rate = 150

def log_lesson(student_id, lesson_date, duration_hours, hourly_rate):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("""INSERT INTO Lessons (student_id, lesson_date, duration_hours, hourly_rate) VALUES(?,?,?,?);""", (student_id, lesson_date, duration_hours, hourly_rate))
    conn.commit()
    conn.close()


def get_all_students():
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute("""SELECT * FROM Students""")
    rows = cursor.fetchall()

    conn.close()
    return rows

def get_unpaid_lessons(student_id):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("""SELECT lesson_id, lesson_date, duration_hours, hourly_rate FROM Lessons WHERE student_id = ? AND is_paid = ?;""", (student_id, 0))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_monthly_unpaid_lessons(student_id, year_month):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    date_format = f"{year_month}-%"
    cursor.execute("""SELECT lesson_date, duration_hours, hourly_rate
FROM Lessons
WHERE student_id = ? AND lesson_date LIKE ? AND is_paid = 0
ORDER BY lesson_date ASC;""", (student_id, date_format ))
    rows = cursor.fetchall()
    conn.close()
    return rows

def mark_month_paid(student_id, year_month):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    date_format = f"{year_month}-%"
    year_extract = year_month[0:4]
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("""SELECT COALESCE(SUM(Lessons.duration_hours*Lessons.hourly_rate),0)
                        FROM Lessons
                        WHERE student_id = ? AND lesson_date LIKE ? AND is_paid = 0;""",(student_id, date_format))
    amount = cursor.fetchone()[0]
    if amount > 0:
        cursor.execute("INSERT INTO IncomeGen(amount, paid_year) VALUES (?,?);", (amount, year_extract))
    cursor.execute("""UPDATE Lessons SET is_paid = 1 WHERE student_id = ? AND lesson_date LIKE ? AND is_paid = 0;""", (student_id, date_format))
    rows = cursor.rowcount
    conn.commit()
    conn.close()
    return rows

def get_income_by_year(year):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT COALESCE(SUM(amount),0.0)
                    FROM IncomeGen
                    WHERE paid_year = ?;""", (str(year),))
    total = cursor.fetchone()[0]
    conn.close()
    return total

# Trying to do the summation by stitching tables together 
def get_monthly_invoice_total(student_id, year_month):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    date_format = f"{year_month}-%"
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("""SELECT Students.name, COALESCE(SUM(Lessons.duration_hours * Lessons.hourly_rate), 0)
FROM Lessons
JOIN Students ON lessons.student_id = Students.student_id
WHERE Lessons.student_id = ? AND Lessons.lesson_date LIKE ? AND is_paid = 0;""", (student_id,date_format))
    rows = cursor.fetchone()
    conn.close()
    return rows


def delete_monthly_lessons(student_id, year_month):
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    date_format = f"{year_month}-%"
    cursor.execute("DELETE FROM Lessons WHERE student_id = ? AND lesson_date LIKE ?;", (student_id, date_format))
    rows = cursor.rowcount
    conn.commit()
    conn.close()
    return rows

def delete_all_lessons():
    conn = sq3.connect("tutoring.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("DELETE FROM Lessons;")
    conn.commit()
    conn.close()

