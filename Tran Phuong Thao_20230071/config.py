"""
Configuration and Calculation Rules for Student Grade Management Software.
Topic 11: Development of Student Grade Management and Academic Performance Tracking Software
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "student_grades.db")

APP_TITLE = "Student Grade Management & Academic Performance Tracking System"
WINDOW_SIZE = "1180x720"

# Assessment weights (must sum to 1.0)
WEIGHT_ATTENDANCE = 0.10   # 10%
WEIGHT_MIDTERM = 0.30      # 30%
WEIGHT_FINAL = 0.60        # 60%

# Grade scale mapping: (min_score_10, letter_grade, gpa_4_scale, classification)
GRADE_RULES = [
    (8.5, "A", 4.0, "Excellent"),
    (7.0, "B", 3.0, "Good"),
    (5.5, "C", 2.0, "Average"),
    (4.0, "D", 1.0, "Pass"),
    (0.0, "F", 0.0, "Fail"),
]
