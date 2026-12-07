"""
Business logic, input validation, grade calculation rules, and CSV export.
All functions are standalone (no classes / no self).
"""

import csv
import re
from config import WEIGHT_ATTENDANCE, WEIGHT_MIDTERM, WEIGHT_FINAL, GRADE_RULES


def validate_auth_inputs(username, password, full_name=None, confirm_password=None):
    username = username.strip()
    if not username or len(username) < 3:
        return False, "Username must be at least 3 characters long."
    if not re.match(r"^[A-Za-z0-9_]+$", username):
        return False, "Username can only contain letters, numbers, and underscores."
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if full_name is not None:
        if not full_name.strip():
            return False, "Full name cannot be empty."
    if confirm_password is not None:
        if password != confirm_password:
            return False, "Passwords do not match."
    return True, "Valid"


def validate_student_inputs(student_id, full_name, email, major, cohort):
    if not student_id.strip():
        return False, "Student ID is required."
    if not full_name.strip():
        return False, "Full name is required."
    if not email.strip() or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
        return False, "Please enter a valid email address."
    if not major.strip():
        return False, "Major is required."
    if not cohort.strip():
        return False, "Cohort is required."
    return True, "Valid"


def validate_course_inputs(course_id, course_name, credits_str):
    if not course_id.strip():
        return False, "Course ID is required."
    if not course_name.strip():
        return False, "Course Name is required."
    try:
        credits = int(credits_str)
        if credits <= 0 or credits > 15:
            return False, "Credits must be an integer between 1 and 15."
    except ValueError:
        return False, "Credits must be a valid integer."
    return True, credits


def validate_score(value_str, label):
    try:
        val = float(value_str)
        if val < 0.0 or val > 10.0:
            return False, f"{label} score must be between 0.0 and 10.0."
        return True, round(val, 2)
    except ValueError:
        return False, f"{label} score must be a valid number."


def calculate_grade_metrics(attendance, midterm, final_exam):
    """
    Formula:
      total_10 = 0.10 * attendance + 0.30 * midterm + 0.60 * final_exam
    Maps total_10 to letter grade, 4.0 GPA scale, and Pass/Fail status.
    """
    raw_total = (
        attendance * WEIGHT_ATTENDANCE
        + midterm * WEIGHT_MIDTERM
        + final_exam * WEIGHT_FINAL
    )
    total_10 = round(raw_total, 2)

    letter_grade = "F"
    gpa_4 = 0.0
    for min_score, letter, gpa, _ in GRADE_RULES:
        if total_10 >= min_score:
            letter_grade = letter
            gpa_4 = gpa
            break

    status = "Pass" if total_10 >= 4.0 else "Fail"
    return total_10, letter_grade, gpa_4, status


def classify_academic_standing(gpa_4, courses_taken):
    if courses_taken == 0:
        return "No Grades Yet"
    if gpa_4 >= 3.6:
        return "Excellent (Honors)"
    if gpa_4 >= 3.2:
        return "Very Good"
    if gpa_4 >= 2.5:
        return "Good"
    if gpa_4 >= 2.0:
        return "Satisfactory"
    return "Academic Warning"


def export_records_to_csv(filepath, headers, rows):
    try:
        with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        return True, f"Exported {len(rows)} records to {filepath}"
    except Exception as exc:
        return False, f"Failed to export CSV: {exc}"
