"""
Database layer using SQLite3 (Procedural design without classes/self).
Handles schema creation, password hashing, user authentication,
CRUD operations for students, courses, and grades, and sample data seeding.
"""

import hashlib
import os
import sqlite3
from config import DB_PATH, DATA_DIR


def get_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def hash_password(password, salt="EAUT_IIT3241_SALT"):
    salted = f"{salt}:{password}".encode("utf-8")
    return hashlib.sha256(salted).hexdigest()


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Users table for Login / Registration
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Lecturer',
            password_hash TEXT NOT NULL
        )
    """)

    # Students table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            major TEXT NOT NULL,
            cohort TEXT NOT NULL
        )
    """)

    # Courses table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id TEXT PRIMARY KEY,
            course_name TEXT NOT NULL,
            credits INTEGER NOT NULL CHECK(credits > 0)
        )
    """)

    # Grades / Assessments table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            semester TEXT NOT NULL,
            attendance REAL NOT NULL CHECK(attendance >= 0 AND attendance <= 10),
            midterm REAL NOT NULL CHECK(midterm >= 0 AND midterm <= 10),
            final_exam REAL NOT NULL CHECK(final_exam >= 0 AND final_exam <= 10),
            total_10 REAL NOT NULL,
            letter_grade TEXT NOT NULL,
            gpa_4 REAL NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(student_id, course_id, semester),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def seed_sample_data():
    init_db()
    conn = get_connection()
    cur = conn.cursor()

    # Seed default admin/lecturer user if empty
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (username, full_name, role, password_hash) VALUES (?, ?, ?, ?)",
            ("admin", "Dr. Nguyen Van A", "Lecturer", hash_password("admin123")),
        )

    # Seed sample students if empty
    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        sample_students = [
            ("SV001", "Tran Minh Khoa", "khoa.tm@eaut.edu.vn", "Information Technology", "K14"),
            ("SV002", "Le Thi Thu Ha", "ha.ltt@eaut.edu.vn", "Software Engineering", "K14"),
            ("SV003", "Pham Hoang Nam", "nam.ph@eaut.edu.vn", "Data Science", "K14"),
            ("SV004", "Nguyen Ngoc Mai", "mai.nn@eaut.edu.vn", "Information Technology", "K15"),
            ("SV005", "Do Quang Huy", "huy.dq@eaut.edu.vn", "Computer Networks", "K15"),
        ]
        cur.executemany(
            "INSERT INTO students (student_id, full_name, email, major, cohort) VALUES (?, ?, ?, ?, ?)",
            sample_students,
        )

    # Seed sample courses if empty
    cur.execute("SELECT COUNT(*) FROM courses")
    if cur.fetchone()[0] == 0:
        sample_courses = [
            ("IIT3241", "Programming with Python", 3),
            ("IIT3102", "Database Management Systems", 3),
            ("IIT3205", "Data Structures and Algorithms", 4),
            ("MAT1101", "Discrete Mathematics", 3),
        ]
        cur.executemany(
            "INSERT INTO courses (course_id, course_name, credits) VALUES (?, ?, ?)",
            sample_courses,
        )

    # Seed sample grades if empty
    cur.execute("SELECT COUNT(*) FROM grades")
    if cur.fetchone()[0] == 0:
        sample_grades = [
            ("SV001", "IIT3241", "2026-1", 9.0, 8.5, 9.0, 8.85, "A", 4.0, "Pass"),
            ("SV001", "IIT3102", "2026-1", 8.0, 7.5, 8.0, 7.85, "B", 3.0, "Pass"),
            ("SV002", "IIT3241", "2026-1", 9.5, 9.0, 9.5, 9.35, "A", 4.0, "Pass"),
            ("SV002", "IIT3205", "2026-1", 8.5, 8.0, 8.5, 8.35, "B", 3.0, "Pass"),
            ("SV003", "IIT3241", "2026-1", 7.0, 6.0, 5.5, 5.80, "C", 2.0, "Pass"),
            ("SV004", "MAT1101", "2026-1", 6.0, 4.5, 4.0, 4.35, "D", 1.0, "Pass"),
            ("SV005", "IIT3102", "2026-1", 5.0, 3.5, 3.0, 3.35, "F", 0.0, "Fail"),
        ]
        cur.executemany(
            """INSERT INTO grades
               (student_id, course_id, semester, attendance, midterm, final_exam,
                total_10, letter_grade, gpa_4, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            sample_grades,
        )

    conn.commit()
    conn.close()


# --- Authentication Operations ---
def register_user(username, full_name, role, password):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, full_name, role, password_hash) VALUES (?, ?, ?, ?)",
            (username, full_name, role, hash_password(password)),
        )
        conn.commit()
        return True, "Account registered successfully."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose another."
    except Exception as exc:
        return False, f"Database error: {exc}"
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, username, full_name, role FROM users WHERE username = ? AND password_hash = ?",
        (username, hash_password(password)),
    )
    row = cur.fetchone()
    conn.close()
    return row


# --- Student CRUD ---
def fetch_all_students(keyword=""):
    conn = get_connection()
    cur = conn.cursor()
    if keyword.strip():
        like = f"%{keyword.strip()}%"
        cur.execute(
            """SELECT student_id, full_name, email, major, cohort
               FROM students
               WHERE student_id LIKE ? OR full_name LIKE ? OR major LIKE ?
               ORDER BY student_id""",
            (like, like, like),
        )
    else:
        cur.execute("SELECT student_id, full_name, email, major, cohort FROM students ORDER BY student_id")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_student(student_id, full_name, email, major, cohort):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO students (student_id, full_name, email, major, cohort) VALUES (?, ?, ?, ?, ?)",
            (student_id, full_name, email, major, cohort),
        )
        conn.commit()
        return True, "Student added successfully."
    except sqlite3.IntegrityError:
        return False, f"Student ID '{student_id}' already exists."
    except Exception as exc:
        return False, f"Error adding student: {exc}"
    finally:
        conn.close()


def update_student(student_id, full_name, email, major, cohort):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """UPDATE students
           SET full_name = ?, email = ?, major = ?, cohort = ?
           WHERE student_id = ?""",
        (full_name, email, major, cohort, student_id),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated:
        return True, "Student updated successfully."
    return False, "Student ID not found."


def delete_student(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted:
        return True, "Student and associated grade records deleted."
    return False, "Student ID not found."


# --- Course CRUD ---
def fetch_all_courses(keyword=""):
    conn = get_connection()
    cur = conn.cursor()
    if keyword.strip():
        like = f"%{keyword.strip()}%"
        cur.execute(
            """SELECT course_id, course_name, credits
               FROM courses
               WHERE course_id LIKE ? OR course_name LIKE ?
               ORDER BY course_id""",
            (like, like),
        )
    else:
        cur.execute("SELECT course_id, course_name, credits FROM courses ORDER BY course_id")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_course(course_id, course_name, credits):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO courses (course_id, course_name, credits) VALUES (?, ?, ?)",
            (course_id, course_name, credits),
        )
        conn.commit()
        return True, "Course added successfully."
    except sqlite3.IntegrityError:
        return False, f"Course ID '{course_id}' already exists."
    except Exception as exc:
        return False, f"Error adding course: {exc}"
    finally:
        conn.close()


def update_course(course_id, course_name, credits):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE courses SET course_name = ?, credits = ? WHERE course_id = ?",
        (course_name, credits, course_id),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated:
        return True, "Course updated successfully."
    return False, "Course ID not found."


def delete_course(course_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted:
        return True, "Course deleted successfully."
    return False, "Course ID not found."


# --- Grade CRUD & Academic Tracking ---
def fetch_grades(keyword="", semester_filter="All", status_filter="All"):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT g.grade_id, g.student_id, s.full_name, g.course_id, c.course_name,
               c.credits, g.semester, g.attendance, g.midterm, g.final_exam,
               g.total_10, g.letter_grade, g.gpa_4, g.status
        FROM grades g
        JOIN students s ON g.student_id = s.student_id
        JOIN courses c ON g.course_id = c.course_id
        WHERE 1=1
    """
    params = []
    if keyword.strip():
        like = f"%{keyword.strip()}%"
        query += " AND (g.student_id LIKE ? OR s.full_name LIKE ? OR g.course_id LIKE ? OR c.course_name LIKE ?)"
        params.extend([like, like, like, like])
    if semester_filter and semester_filter != "All":
        query += " AND g.semester = ?"
        params.append(semester_filter)
    if status_filter and status_filter != "All":
        query += " AND g.status = ?"
        params.append(status_filter)

    query += " ORDER BY g.student_id, g.semester, g.course_id"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows


def add_grade(student_id, course_id, semester, attendance, midterm, final_exam,
              total_10, letter_grade, gpa_4, status):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO grades
               (student_id, course_id, semester, attendance, midterm, final_exam,
                total_10, letter_grade, gpa_4, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (student_id, course_id, semester, attendance, midterm, final_exam,
             total_10, letter_grade, gpa_4, status),
        )
        conn.commit()
        return True, "Grade record saved successfully."
    except sqlite3.IntegrityError:
        return False, "Duplicate record: Grade for this student, course, and semester already exists."
    except Exception as exc:
        return False, f"Error saving grade: {exc}"
    finally:
        conn.close()


def update_grade(grade_id, attendance, midterm, final_exam,
                 total_10, letter_grade, gpa_4, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """UPDATE grades
           SET attendance = ?, midterm = ?, final_exam = ?,
               total_10 = ?, letter_grade = ?, gpa_4 = ?, status = ?
           WHERE grade_id = ?""",
        (attendance, midterm, final_exam, total_10, letter_grade, gpa_4, status, grade_id),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated:
        return True, "Grade record updated successfully."
    return False, "Grade record not found."


def delete_grade(grade_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM grades WHERE grade_id = ?", (grade_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted:
        return True, "Grade record deleted."
    return False, "Grade record not found."


def fetch_distinct_semesters():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT semester FROM grades ORDER BY semester")
    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return rows


def fetch_student_performance_summary():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.student_id, s.full_name, s.major,
               COUNT(g.grade_id) AS courses_taken,
               COALESCE(SUM(c.credits), 0) AS total_credits,
               COALESCE(SUM(CASE WHEN g.status = 'Pass' THEN c.credits ELSE 0 END), 0) AS earned_credits,
               ROUND(COALESCE(SUM(g.total_10 * c.credits) / NULLIF(SUM(c.credits), 0), 0), 2) AS weighted_avg_10,
               ROUND(COALESCE(SUM(g.gpa_4 * c.credits) / NULLIF(SUM(c.credits), 0), 0), 2) AS cumulative_gpa_4
        FROM students s
        LEFT JOIN grades g ON s.student_id = g.student_id
        LEFT JOIN courses c ON g.course_id = c.course_id
        GROUP BY s.student_id, s.full_name, s.major
        ORDER BY cumulative_gpa_4 DESC, s.student_id ASC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
