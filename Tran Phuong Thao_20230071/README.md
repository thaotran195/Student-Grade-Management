# Student Grade Management and Academic Performance Tracking Software

**Course:** Programming with Python (IIT3241) — East Asia University of Technology (EAUT)  
**Exam Code:** CSPY01 — Topic 11  

## 1. Overview
A desktop Python application built with **Tkinter (`ttk`)** and **SQLite3** (procedural architecture without classes/`self`) for managing students, courses, assessment scores, GPA calculation, and academic standing tracking.

## 2. Project Structure
```text
StudentName_StudentID_pythonFinal/
├── main.py              # Entry point: initializes database and opens Login/Register UI
├── auth_ui.py           # Login and Registration interface (ttk.Notebook, ttk.Entry, ttk.Combobox, ttk.Button)
├── main_ui.py           # Main management workspace (Grades, Students, Courses, Academic Performance Tracking)
├── logic.py             # Input validation, weighted grade calculation, GPA rules, and CSV export
├── database.py          # SQLite3 schema, SHA-256 password hashing, CRUD operations, and sample seeding
├── config.py            # Constants, assessment weights, and grade scale rules
├── requirements.txt     # Dependencies (uses Python 3.8+ standard library)
├── README.md            # Setup, execution, calculation rules, and test documentation
└── data/
    └── student_grades.db # Auto-generated SQLite database with initial sample data
```

## 3. Installation & Launch Instructions
1. Ensure **Python 3.8 or higher** is installed (with built-in `tkinter` and `sqlite3`).
2. Extract the ZIP archive and open a terminal inside the project folder:
   ```bash
   cd StudentName_StudentID_pythonFinal
   ```
3. Run the application:
   ```bash
   python main.py
   ```
4. **Default Demo Account:**
   - **Username:** `admin`
   - **Password:** `admin123`
   *(You can also register a new Lecturer/Staff account directly on the **Register** tab.)*

## 4. Documented Calculation Rules
- **10-Point Weighted Course Total:**
  $$	ext{Total}_{10} = 0.10 	imes 	ext{Attendance} + 0.30 	imes 	ext{Midterm} + 0.60 	imes 	ext{Final}$$
- **Letter Grade & 4.0 GPA Conversion:**
  - `8.5 - 10.0` $ightarrow$ **A** (`4.0` GPA) — Pass
  - `7.0 - 8.49` $ightarrow$ **B** (`3.0` GPA) — Pass
  - `5.5 - 6.99` $ightarrow$ **C** (`2.0` GPA) — Pass
  - `4.0 - 5.49` $ightarrow$ **D** (`1.0` GPA) — Pass
  - `0.0 - 3.99` $ightarrow$ **F** (`0.0` GPA) — Fail
- **Cumulative GPA (4.0 Scale):**
  $$	ext{Cumulative GPA} = rac{\sum (	ext{GPA}_i 	imes 	ext{Credits}_i)}{\sum 	ext{Credits}_i}$$
- **Academic Standing:**
  - `GPA >= 3.60`: Excellent (Honors)
  - `3.20 <= GPA < 3.60`: Very Good
  - `2.50 <= GPA < 3.20`: Good
  - `2.00 <= GPA < 2.50`: Satisfactory
  - `GPA < 2.00`: Academic Warning
