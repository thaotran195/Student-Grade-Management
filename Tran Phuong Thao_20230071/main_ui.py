"""
Main Application GUI for Student Grade Management & Academic Performance Tracking.
Uses ttk.Entry, ttk.Label, ttk.Combobox, ttk.Button, and ttk.Treeview.
Strictly procedural — does NOT use classes or `self`.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config import APP_TITLE, WINDOW_SIZE
import database
import logic


def open_main_window(current_user, on_logout):
    """
    Launches the main workspace window after successful login.
    current_user = (user_id, username, full_name, role)
    """
    _, username, full_name, role = current_user

    root = tk.Tk()
    root.title(f"{APP_TITLE} - Logged in as {full_name} ({role})")
    root.geometry(WINDOW_SIZE)
    root.minsize(1050, 650)

    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
    style.configure("Treeview", rowheight=25, font=("Segoe UI", 9))

    # ================= TOP BAR =================
    top_bar = ttk.Frame(root, padding="12 8 12 8")
    top_bar.pack(fill="x")

    ttk.Label(
        top_bar,
        text="STUDENT GRADE & ACADEMIC PERFORMANCE SYSTEM",
        font=("Segoe UI", 13, "bold"),
        foreground="#1b4f72",
    ).pack(side="left")

    def handle_logout():
        if messagebox.askyesno("Logout", "Do you want to log out of the current session?", parent=root):
            root.destroy()
            on_logout()

    ttk.Button(top_bar, text="Logout", command=handle_logout).pack(side="right", padx=(10, 0))
    ttk.Label(
        top_bar,
        text=f"User: {full_name} (@{username}) | Role: {role}",
        font=("Segoe UI", 9, "bold"),
        foreground="#2e4053",
    ).pack(side="right")

    # Status bar variable
    status_var = tk.StringVar(value="Ready.")

    # ================= NOTEBOOK TABS =================
    notebook = ttk.Notebook(root, padding="10 5 10 5")
    notebook.pack(fill="both", expand=True)

    tab_grades = ttk.Frame(notebook, padding="10")
    tab_students = ttk.Frame(notebook, padding="10")
    tab_courses = ttk.Frame(notebook, padding="10")
    tab_tracking = ttk.Frame(notebook, padding="10")

    notebook.add(tab_grades, text="  Grade Entry & Records  ")
    notebook.add(tab_students, text="  Student Management  ")
    notebook.add(tab_courses, text="  Course Management  ")
    notebook.add(tab_tracking, text="  Academic Performance Tracking  ")

    # =========================================================================
    # TAB 1: GRADE ENTRY & RECORDS
    # =========================================================================
    grade_form = ttk.LabelFrame(tab_grades, text="Grade Input & Calculation (10% Att | 30% Mid | 60% Final)", padding="10")
    grade_form.pack(fill="x", pady=(0, 8))

    selected_grade_id = {"id": None}

    g_student_var = tk.StringVar()
    g_course_var = tk.StringVar()
    g_semester_var = tk.StringVar(value="2026-1")
    g_att_var = tk.StringVar()
    g_mid_var = tk.StringVar()
    g_final_var = tk.StringVar()
    g_preview_var = tk.StringVar(value="Total (10): -- | Letter: -- | GPA (4.0): -- | Status: --")

    # Row 0
    ttk.Label(grade_form, text="Student:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
    combo_g_student = ttk.Combobox(grade_form, textvariable=g_student_var, width=28, state="readonly")
    combo_g_student.grid(row=0, column=1, sticky="w", padx=5, pady=4)

    ttk.Label(grade_form, text="Course:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
    combo_g_course = ttk.Combobox(grade_form, textvariable=g_course_var, width=30, state="readonly")
    combo_g_course.grid(row=0, column=3, sticky="w", padx=5, pady=4)

    ttk.Label(grade_form, text="Semester:").grid(row=0, column=4, sticky="w", padx=5, pady=4)
    combo_g_semester = ttk.Combobox(
        grade_form,
        textvariable=g_semester_var,
        values=["2025-1", "2025-2", "2026-1", "2026-2"],
        width=12,
    )
    combo_g_semester.grid(row=0, column=5, sticky="w", padx=5, pady=4)

    # Row 1
    ttk.Label(grade_form, text="Attendance (0-10):").grid(row=1, column=0, sticky="w", padx=5, pady=4)
    entry_g_att = ttk.Entry(grade_form, textvariable=g_att_var, width=15)
    entry_g_att.grid(row=1, column=1, sticky="w", padx=5, pady=4)

    ttk.Label(grade_form, text="Midterm (0-10):").grid(row=1, column=2, sticky="w", padx=5, pady=4)
    entry_g_mid = ttk.Entry(grade_form, textvariable=g_mid_var, width=15)
    entry_g_mid.grid(row=1, column=3, sticky="w", padx=5, pady=4)

    ttk.Label(grade_form, text="Final Exam (0-10):").grid(row=1, column=4, sticky="w", padx=5, pady=4)
    entry_g_final = ttk.Entry(grade_form, textvariable=g_final_var, width=15)
    entry_g_final.grid(row=1, column=5, sticky="w", padx=5, pady=4)

    # Row 2: Live preview & action buttons
    ttk.Label(
        grade_form,
        textvariable=g_preview_var,
        font=("Segoe UI", 9, "bold"),
        foreground="#117864",
    ).grid(row=2, column=0, columnspan=4, sticky="w", padx=5, pady=(6, 2))

    def preview_grade_calc():
        ok1, att = logic.validate_score(g_att_var.get(), "Attendance")
        ok2, mid = logic.validate_score(g_mid_var.get(), "Midterm")
        ok3, fin = logic.validate_score(g_final_var.get(), "Final")
        if not (ok1 and ok2 and ok3):
            err = att if not ok1 else (mid if not ok2 else fin)
            messagebox.showwarning("Invalid Score", err, parent=root)
            return None
        total_10, letter, gpa_4, status = logic.calculate_grade_metrics(att, mid, fin)
        g_preview_var.set(
            f"Total (10): {total_10:.2f} | Letter: {letter} | GPA (4.0): {gpa_4:.1f} | Status: {status}"
        )
        return att, mid, fin, total_10, letter, gpa_4, status

    def clear_grade_form():
        selected_grade_id["id"] = None
        g_att_var.set("")
        g_mid_var.set("")
        g_final_var.set("")
        g_preview_var.set("Total (10): -- | Letter: -- | GPA (4.0): -- | Status: --")
        combo_g_student.config(state="readonly")
        combo_g_course.config(state="readonly")
        combo_g_semester.config(state="normal")

    def handle_add_grade():
        if not g_student_var.get() or not g_course_var.get() or not g_semester_var.get().strip():
            messagebox.showwarning("Missing Info", "Please select Student, Course, and Semester.", parent=root)
            return
        calc = preview_grade_calc()
        if not calc:
            return
        att, mid, fin, total_10, letter, gpa_4, status = calc
        student_id = g_student_var.get().split(" - ")[0].strip()
        course_id = g_course_var.get().split(" - ")[0].strip()
        semester = g_semester_var.get().strip()

        ok, msg = database.add_grade(
            student_id, course_id, semester, att, mid, fin, total_10, letter, gpa_4, status
        )
        if ok:
            status_var.set(msg)
            clear_grade_form()
            refresh_all_views()
        else:
            messagebox.showerror("Save Error", msg, parent=root)

    def handle_update_grade():
        if selected_grade_id["id"] is None:
            messagebox.showinfo("Select Record", "Please select a grade record in the table to update.", parent=root)
            return
        calc = preview_grade_calc()
        if not calc:
            return
        att, mid, fin, total_10, letter, gpa_4, status = calc
        ok, msg = database.update_grade(
            selected_grade_id["id"], att, mid, fin, total_10, letter, gpa_4, status
        )
        if ok:
            status_var.set(msg)
            clear_grade_form()
            refresh_all_views()
        else:
            messagebox.showerror("Update Error", msg, parent=root)

    def handle_delete_grade():
        if selected_grade_id["id"] is None:
            messagebox.showinfo("Select Record", "Please select a grade record in the table to delete.", parent=root)
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this grade record?", parent=root):
            ok, msg = database.delete_grade(selected_grade_id["id"])
            if ok:
                status_var.set(msg)
                clear_grade_form()
                refresh_all_views()
            else:
                messagebox.showerror("Delete Error", msg, parent=root)

    btn_grade_frame = ttk.Frame(grade_form)
    btn_grade_frame.grid(row=2, column=4, columnspan=2, sticky="e", padx=5, pady=(6, 2))
    ttk.Button(btn_grade_frame, text="Calculate", command=preview_grade_calc).pack(side="left", padx=2)
    ttk.Button(btn_grade_frame, text="Save New", command=handle_add_grade).pack(side="left", padx=2)
    ttk.Button(btn_grade_frame, text="Update", command=handle_update_grade).pack(side="left", padx=2)
    ttk.Button(btn_grade_frame, text="Delete", command=handle_delete_grade).pack(side="left", padx=2)
    ttk.Button(btn_grade_frame, text="Clear", command=clear_grade_form).pack(side="left", padx=2)

    # Search & Filter bar for Grades
    grade_filter_bar = ttk.Frame(tab_grades)
    grade_filter_bar.pack(fill="x", pady=(0, 6))

    g_search_var = tk.StringVar()
    g_filter_sem_var = tk.StringVar(value="All")
    g_filter_status_var = tk.StringVar(value="All")

    ttk.Label(grade_filter_bar, text="Search (ID/Name/Course):").pack(side="left", padx=(0, 4))
    ttk.Entry(grade_filter_bar, textvariable=g_search_var, width=25).pack(side="left", padx=(0, 10))

    ttk.Label(grade_filter_bar, text="Semester:").pack(side="left", padx=(0, 4))
    combo_filter_sem = ttk.Combobox(grade_filter_bar, textvariable=g_filter_sem_var, width=10, state="readonly")
    combo_filter_sem.pack(side="left", padx=(0, 10))

    ttk.Label(grade_filter_bar, text="Status:").pack(side="left", padx=(0, 4))
    combo_filter_status = ttk.Combobox(
        grade_filter_bar,
        textvariable=g_filter_status_var,
        values=["All", "Pass", "Fail"],
        width=8,
        state="readonly",
    )
    combo_filter_status.pack(side="left", padx=(0, 10))

    def load_grade_table():
        for item in tree_grades.get_children():
            tree_grades.delete(item)
        rows = database.fetch_grades(
            g_search_var.get(), g_filter_sem_var.get(), g_filter_status_var.get()
        )
        for r in rows:
            # r = (grade_id, student_id, full_name, course_id, course_name, credits, semester, att, mid, fin, total_10, letter, gpa_4, status)
            tree_grades.insert("", "end", values=r)

    def reset_grade_filters():
        g_search_var.set("")
        g_filter_sem_var.set("All")
        g_filter_status_var.set("All")
        load_grade_table()

    ttk.Button(grade_filter_bar, text="Filter", command=load_grade_table).pack(side="left", padx=2)
    ttk.Button(grade_filter_bar, text="Reset", command=reset_grade_filters).pack(side="left", padx=2)

    # Grade Treeview
    grade_cols = (
        "ID", "Student ID", "Student Name", "Course ID", "Course Name",
        "Credits", "Semester", "Att (10%)", "Mid (30%)", "Final (60%)",
        "Total (10)", "Letter", "GPA (4.0)", "Status"
    )
    grade_tree_frame = ttk.Frame(tab_grades)
    grade_tree_frame.pack(fill="both", expand=True)

    tree_grades = ttk.Treeview(grade_tree_frame, columns=grade_cols, show="headings")
    col_widths_g = [40, 80, 145, 75, 165, 55, 70, 68, 68, 72, 72, 52, 65, 60]
    for col, w in zip(grade_cols, col_widths_g):
        tree_grades.heading(col, text=col)
        tree_grades.column(col, width=w, anchor="center" if w < 100 else "w")

    scroll_g_y = ttk.Scrollbar(grade_tree_frame, orient="vertical", command=tree_grades.yview)
    tree_grades.configure(yscrollcommand=scroll_g_y.set)
    tree_grades.pack(side="left", fill="both", expand=True)
    scroll_g_y.pack(side="right", fill="y")

    def on_grade_select(event):
        sel = tree_grades.selection()
        if not sel:
            return
        vals = tree_grades.item(sel[0], "values")
        selected_grade_id["id"] = int(vals[0])
        g_student_var.set(f"{vals[1]} - {vals[2]}")
        g_course_var.set(f"{vals[3]} - {vals[4]}")
        g_semester_var.set(vals[6])
        g_att_var.set(vals[7])
        g_mid_var.set(vals[8])
        g_final_var.set(vals[9])
        g_preview_var.set(
            f"Total (10): {vals[10]} | Letter: {vals[11]} | GPA (4.0): {vals[12]} | Status: {vals[13]}"
        )
        combo_g_student.config(state="disabled")
        combo_g_course.config(state="disabled")
        combo_g_semester.config(state="disabled")

    tree_grades.bind("<<TreeviewSelect>>", on_grade_select)

    # =========================================================================
    # TAB 2: STUDENT MANAGEMENT
    # =========================================================================
    stu_form = ttk.LabelFrame(tab_students, text="Student Profile Details", padding="10")
    stu_form.pack(fill="x", pady=(0, 8))

    s_id_var = tk.StringVar()
    s_name_var = tk.StringVar()
    s_email_var = tk.StringVar()
    s_major_var = tk.StringVar(value="Information Technology")
    s_cohort_var = tk.StringVar(value="K14")

    ttk.Label(stu_form, text="Student ID:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
    entry_s_id = ttk.Entry(stu_form, textvariable=s_id_var, width=18)
    entry_s_id.grid(row=0, column=1, sticky="w", padx=5, pady=4)

    ttk.Label(stu_form, text="Full Name:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
    ttk.Entry(stu_form, textvariable=s_name_var, width=28).grid(row=0, column=3, sticky="w", padx=5, pady=4)

    ttk.Label(stu_form, text="Email:").grid(row=0, column=4, sticky="w", padx=5, pady=4)
    ttk.Entry(stu_form, textvariable=s_email_var, width=28).grid(row=0, column=5, sticky="w", padx=5, pady=4)

    ttk.Label(stu_form, text="Major:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
    ttk.Combobox(
        stu_form,
        textvariable=s_major_var,
        values=[
            "Information Technology",
            "Software Engineering",
            "Data Science",
            "Computer Networks",
            "Artificial Intelligence",
        ],
        width=24,
    ).grid(row=1, column=1, columnspan=2, sticky="w", padx=5, pady=4)

    ttk.Label(stu_form, text="Cohort:").grid(row=1, column=3, sticky="w", padx=5, pady=4)
    ttk.Combobox(
        stu_form,
        textvariable=s_cohort_var,
        values=["K13", "K14", "K15", "K16"],
        width=12,
    ).grid(row=1, column=4, sticky="w", padx=5, pady=4)

    def clear_student_form():
        entry_s_id.config(state="normal")
        s_id_var.set("")
        s_name_var.set("")
        s_email_var.set("")
        s_major_var.set("Information Technology")
        s_cohort_var.set("K14")

    def handle_add_student():
        sid = s_id_var.get().strip().upper()
        name = s_name_var.get().strip()
        email = s_email_var.get().strip()
        major = s_major_var.get().strip()
        cohort = s_cohort_var.get().strip()

        valid, msg = logic.validate_student_inputs(sid, name, email, major, cohort)
        if not valid:
            messagebox.showwarning("Validation Error", msg, parent=root)
            return
        ok, db_msg = database.add_student(sid, name, email, major, cohort)
        if ok:
            status_var.set(db_msg)
            clear_student_form()
            refresh_all_views()
        else:
            messagebox.showerror("Error", db_msg, parent=root)

    def handle_update_student():
        sid = s_id_var.get().strip().upper()
        name = s_name_var.get().strip()
        email = s_email_var.get().strip()
        major = s_major_var.get().strip()
        cohort = s_cohort_var.get().strip()

        valid, msg = logic.validate_student_inputs(sid, name, email, major, cohort)
        if not valid:
            messagebox.showwarning("Validation Error", msg, parent=root)
            return
        ok, db_msg = database.update_student(sid, name, email, major, cohort)
        if ok:
            status_var.set(db_msg)
            clear_student_form()
            refresh_all_views()
        else:
            messagebox.showerror("Error", db_msg, parent=root)

    def handle_delete_student():
        sid = s_id_var.get().strip().upper()
        if not sid:
            messagebox.showinfo("Select Student", "Please select a student from the list first.", parent=root)
            return
        if messagebox.askyesno(
            "Confirm Delete",
            f"Delete student '{sid}' and all of their grade records?",
            parent=root,
        ):
            ok, db_msg = database.delete_student(sid)
            if ok:
                status_var.set(db_msg)
                clear_student_form()
                refresh_all_views()
            else:
                messagebox.showerror("Error", db_msg, parent=root)

    btn_stu_frame = ttk.Frame(stu_form)
    btn_stu_frame.grid(row=1, column=5, sticky="e", padx=5, pady=4)
    ttk.Button(btn_stu_frame, text="Add Student", command=handle_add_student).pack(side="left", padx=2)
    ttk.Button(btn_stu_frame, text="Update", command=handle_update_student).pack(side="left", padx=2)
    ttk.Button(btn_stu_frame, text="Delete", command=handle_delete_student).pack(side="left", padx=2)
    ttk.Button(btn_stu_frame, text="Clear", command=clear_student_form).pack(side="left", padx=2)

    # Search bar for Students
    stu_search_bar = ttk.Frame(tab_students)
    stu_search_bar.pack(fill="x", pady=(0, 6))
    s_search_var = tk.StringVar()
    ttk.Label(stu_search_bar, text="Search Student (ID/Name/Major):").pack(side="left", padx=(0, 5))
    ttk.Entry(stu_search_bar, textvariable=s_search_var, width=30).pack(side="left", padx=(0, 8))

    def load_student_table():
        for item in tree_students.get_children():
            tree_students.delete(item)
        for r in database.fetch_all_students(s_search_var.get()):
            tree_students.insert("", "end", values=r)

    ttk.Button(stu_search_bar, text="Search", command=load_student_table).pack(side="left", padx=2)
    ttk.Button(
        stu_search_bar,
        text="Show All",
        command=lambda: (s_search_var.set(""), load_student_table()),
    ).pack(side="left", padx=2)

    stu_cols = ("Student ID", "Full Name", "Email", "Major", "Cohort")
    stu_tree_frame = ttk.Frame(tab_students)
    stu_tree_frame.pack(fill="both", expand=True)

    tree_students = ttk.Treeview(stu_tree_frame, columns=stu_cols, show="headings")
    for col, w in zip(stu_cols, [110, 220, 240, 220, 90]):
        tree_students.heading(col, text=col)
        tree_students.column(col, width=w, anchor="center" if w < 120 else "w")

    scroll_s_y = ttk.Scrollbar(stu_tree_frame, orient="vertical", command=tree_students.yview)
    tree_students.configure(yscrollcommand=scroll_s_y.set)
    tree_students.pack(side="left", fill="both", expand=True)
    scroll_s_y.pack(side="right", fill="y")

    def on_student_select(event):
        sel = tree_students.selection()
        if not sel:
            return
        vals = tree_students.item(sel[0], "values")
        entry_s_id.config(state="normal")
        s_id_var.set(vals[0])
        entry_s_id.config(state="disabled")
        s_name_var.set(vals[1])
        s_email_var.set(vals[2])
        s_major_var.set(vals[3])
        s_cohort_var.set(vals[4])

    tree_students.bind("<<TreeviewSelect>>", on_student_select)

    # =========================================================================
    # TAB 3: COURSE MANAGEMENT
    # =========================================================================
    crs_form = ttk.LabelFrame(tab_courses, text="Course Information", padding="10")
    crs_form.pack(fill="x", pady=(0, 8))

    c_id_var = tk.StringVar()
    c_name_var = tk.StringVar()
    c_credits_var = tk.StringVar(value="3")

    ttk.Label(crs_form, text="Course ID:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
    entry_c_id = ttk.Entry(crs_form, textvariable=c_id_var, width=18)
    entry_c_id.grid(row=0, column=1, sticky="w", padx=5, pady=4)

    ttk.Label(crs_form, text="Course Name:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
    ttk.Entry(crs_form, textvariable=c_name_var, width=38).grid(row=0, column=3, sticky="w", padx=5, pady=4)

    ttk.Label(crs_form, text="Credits:").grid(row=0, column=4, sticky="w", padx=5, pady=4)
    ttk.Combobox(
        crs_form,
        textvariable=c_credits_var,
        values=["1", "2", "3", "4", "5"],
        width=8,
    ).grid(row=0, column=5, sticky="w", padx=5, pady=4)

    def clear_course_form():
        entry_c_id.config(state="normal")
        c_id_var.set("")
        c_name_var.set("")
        c_credits_var.set("3")

    def handle_add_course():
        cid = c_id_var.get().strip().upper()
        cname = c_name_var.get().strip()
        valid, res = logic.validate_course_inputs(cid, cname, c_credits_var.get())
        if not valid:
            messagebox.showwarning("Validation Error", res, parent=root)
            return
        ok, db_msg = database.add_course(cid, cname, res)
        if ok:
            status_var.set(db_msg)
            clear_course_form()
            refresh_all_views()
        else:
            messagebox.showerror("Error", db_msg, parent=root)

    def handle_update_course():
        cid = c_id_var.get().strip().upper()
        cname = c_name_var.get().strip()
        valid, res = logic.validate_course_inputs(cid, cname, c_credits_var.get())
        if not valid:
            messagebox.showwarning("Validation Error", res, parent=root)
            return
        ok, db_msg = database.update_course(cid, cname, res)
        if ok:
            status_var.set(db_msg)
            clear_course_form()
            refresh_all_views()
        else:
            messagebox.showerror("Error", db_msg, parent=root)

    def handle_delete_course():
        cid = c_id_var.get().strip().upper()
        if not cid:
            messagebox.showinfo("Select Course", "Please select a course from the list first.", parent=root)
            return
        if messagebox.askyesno(
            "Confirm Delete",
            f"Delete course '{cid}' and all associated grade records?",
            parent=root,
        ):
            ok, db_msg = database.delete_course(cid)
            if ok:
                status_var.set(db_msg)
                clear_course_form()
                refresh_all_views()
            else:
                messagebox.showerror("Error", db_msg, parent=root)

    btn_crs_frame = ttk.Frame(crs_form)
    btn_crs_frame.grid(row=1, column=0, columnspan=6, sticky="e", padx=5, pady=4)
    ttk.Button(btn_crs_frame, text="Add Course", command=handle_add_course).pack(side="left", padx=2)
    ttk.Button(btn_crs_frame, text="Update", command=handle_update_course).pack(side="left", padx=2)
    ttk.Button(btn_crs_frame, text="Delete", command=handle_delete_course).pack(side="left", padx=2)
    ttk.Button(btn_crs_frame, text="Clear", command=clear_course_form).pack(side="left", padx=2)

    crs_cols = ("Course ID", "Course Name", "Credits")
    crs_tree_frame = ttk.Frame(tab_courses)
    crs_tree_frame.pack(fill="both", expand=True)

    tree_courses = ttk.Treeview(crs_tree_frame, columns=crs_cols, show="headings")
    for col, w in zip(crs_cols, [140, 420, 100]):
        tree_courses.heading(col, text=col)
        tree_courses.column(col, width=w, anchor="center" if w <= 140 else "w")

    scroll_c_y = ttk.Scrollbar(crs_tree_frame, orient="vertical", command=tree_courses.yview)
    tree_courses.configure(yscrollcommand=scroll_c_y.set)
    tree_courses.pack(side="left", fill="both", expand=True)
    scroll_c_y.pack(side="right", fill="y")

    def load_course_table():
        for item in tree_courses.get_children():
            tree_courses.delete(item)
        for r in database.fetch_all_courses():
            tree_courses.insert("", "end", values=r)

    def on_course_select(event):
        sel = tree_courses.selection()
        if not sel:
            return
        vals = tree_courses.item(sel[0], "values")
        entry_c_id.config(state="normal")
        c_id_var.set(vals[0])
        entry_c_id.config(state="disabled")
        c_name_var.set(vals[1])
        c_credits_var.set(vals[2])

    tree_courses.bind("<<TreeviewSelect>>", on_course_select)

    # =========================================================================
    # TAB 4: ACADEMIC PERFORMANCE TRACKING & EXPORT
    # =========================================================================
    summary_header = ttk.Frame(tab_tracking)
    summary_header.pack(fill="x", pady=(0, 8))

    kpi_var = tk.StringVar(value="Total Students: 0 | Average Cohort GPA (4.0): 0.00 | Academic Warnings: 0")
    ttk.Label(
        summary_header,
        textvariable=kpi_var,
        font=("Segoe UI", 10, "bold"),
        foreground="#1b4f72",
    ).pack(side="left")

    def handle_export_csv():
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="academic_performance_report.csv",
            title="Export Academic Performance Summary",
        )
        if not filepath:
            return
        headers = [
            "Student ID", "Full Name", "Major", "Courses Taken",
            "Attempted Credits", "Earned Credits", "Weighted Avg (10)",
            "Cumulative GPA (4.0)", "Academic Standing"
        ]
        rows = [tree_tracking.item(item, "values") for item in tree_tracking.get_children()]
        ok, msg = logic.export_records_to_csv(filepath, headers, rows)
        if ok:
            messagebox.showinfo("Export Complete", msg, parent=root)
            status_var.set(msg)
        else:
            messagebox.showerror("Export Error", msg, parent=root)

    ttk.Button(summary_header, text="Export Summary to CSV", command=handle_export_csv).pack(side="right")

    track_cols = (
        "Student ID", "Full Name", "Major", "Courses",
        "Attempted Cr", "Earned Cr", "Weighted Avg (10)",
        "Cumulative GPA (4.0)", "Academic Standing"
    )
    track_tree_frame = ttk.Frame(tab_tracking)
    track_tree_frame.pack(fill="both", expand=True)

    tree_tracking = ttk.Treeview(track_tree_frame, columns=track_cols, show="headings")
    track_widths = [95, 180, 175, 70, 95, 85, 120, 135, 155]
    for col, w in zip(track_cols, track_widths):
        tree_tracking.heading(col, text=col)
        tree_tracking.column(col, width=w, anchor="center" if w < 150 else "w")

    scroll_t_y = ttk.Scrollbar(track_tree_frame, orient="vertical", command=tree_tracking.yview)
    tree_tracking.configure(yscrollcommand=scroll_t_y.set)
    tree_tracking.pack(side="left", fill="both", expand=True)
    scroll_t_y.pack(side="right", fill="y")

    def load_tracking_table():
        for item in tree_tracking.get_children():
            tree_tracking.delete(item)
        summary_rows = database.fetch_student_performance_summary()
        total_students = len(summary_rows)
        gpa_sum = 0.0
        graded_students = 0
        warnings = 0

        for r in summary_rows:
            sid, fname, major, c_taken, att_cr, earn_cr, w_avg10, cum_gpa4 = r
            standing = logic.classify_academic_standing(cum_gpa4, c_taken)
            if c_taken > 0:
                gpa_sum += cum_gpa4
                graded_students += 1
                if cum_gpa4 < 2.0:
                    warnings += 1
            tree_tracking.insert(
                "",
                "end",
                values=(sid, fname, major, c_taken, att_cr, earn_cr, f"{w_avg10:.2f}", f"{cum_gpa4:.2f}", standing),
            )

        avg_gpa = round(gpa_sum / graded_students, 2) if graded_students else 0.0
        kpi_var.set(
            f"Total Students: {total_students} | Average Cohort GPA (4.0): {avg_gpa:.2f} | Academic Warnings: {warnings}"
        )

    # ================= REFRESH ALL =================
    def refresh_all_views():
        # Update combobox lists in Grade tab
        students = database.fetch_all_students()
        combo_g_student["values"] = [f"{s[0]} - {s[1]}" for s in students]

        courses = database.fetch_all_courses()
        combo_g_course["values"] = [f"{c[0]} - {c[1]}" for c in courses]

        sems = ["All"] + database.fetch_distinct_semesters()
        combo_filter_sem["values"] = sems
        if g_filter_sem_var.get() not in sems:
            g_filter_sem_var.set("All")

        load_grade_table()
        load_student_table()
        load_course_table()
        load_tracking_table()

    # Bottom Status Bar
    status_bar = ttk.Label(root, textvariable=status_var, relief="sunken", anchor="w", padding="8 3")
    status_bar.pack(fill="x", side="bottom")

    refresh_all_views()
    root.mainloop()
