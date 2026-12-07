"""
Authentication Interface (Login & Registration) built with Tkinter & ttk.
Strictly procedural — does NOT use classes or `self`.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import database
import logic


def open_auth_window(on_login_success):
    """
    Displays the Login / Register window.
    Calls `on_login_success(user_tuple)` upon valid authentication.
    """
    root = tk.Tk()
    root.title("Login & Registration - Student Grade Management System")
    root.geometry("460x450")
    root.resizable(False, False)

    # Center window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (460 // 2)
    y = (root.winfo_screenheight() // 2) - (450 // 2)
    root.geometry(f"460x450+{x}+{y}")

    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    header_frame = ttk.Frame(root, padding="15 15 15 5")
    header_frame.pack(fill="x")

    ttk.Label(
        header_frame,
        text="ACADEMIC GRADE TRACKING SYSTEM",
        font=("Segoe UI", 13, "bold"),
        foreground="#1b4f72",
    ).pack()
    ttk.Label(
        header_frame,
        text="Sign in to manage students, courses, and grades",
        font=("Segoe UI", 9),
        foreground="#555555",
    ).pack(pady=(2, 0))

    notebook = ttk.Notebook(root, padding="15 10 15 10")
    notebook.pack(fill="both", expand=True)

    # ================= TAB 1: LOGIN =================
    login_tab = ttk.Frame(notebook, padding="20 15 20 15")
    notebook.add(login_tab, text="   Login   ")

    login_user_var = tk.StringVar(value="admin")
    login_pass_var = tk.StringVar(value="admin123")
    show_login_pw_var = tk.BooleanVar(value=False)

    ttk.Label(login_tab, text="Username:", font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 2))
    entry_login_user = ttk.Entry(login_tab, textvariable=login_user_var, font=("Segoe UI", 10))
    entry_login_user.pack(fill="x", ipady=3)

    ttk.Label(login_tab, text="Password:", font=("Segoe UI", 10)).pack(anchor="w", pady=(12, 2))
    entry_login_pass = ttk.Entry(login_tab, textvariable=login_pass_var, show="*", font=("Segoe UI", 10))
    entry_login_pass.pack(fill="x", ipady=3)

    def toggle_login_password():
        entry_login_pass.config(show="" if show_login_pw_var.get() else "*")

    ttk.Checkbutton(
        login_tab,
        text="Show password",
        variable=show_login_pw_var,
        command=toggle_login_password,
    ).pack(anchor="w", pady=(6, 12))

    def handle_login(event=None):
        username = login_user_var.get().strip()
        password = login_pass_var.get()
        if not username or not password:
            messagebox.showwarning("Missing Input", "Please enter both username and password.", parent=root)
            return

        user = database.authenticate_user(username, password)
        if user:
            root.destroy()
            on_login_success(user)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.", parent=root)

    ttk.Button(login_tab, text="Login", command=handle_login).pack(fill="x", ipady=5, pady=(5, 8))
    ttk.Label(
        login_tab,
        text="Default demo account: admin / admin123",
        font=("Segoe UI", 8, "italic"),
        foreground="#666666",
    ).pack(anchor="center")

    entry_login_pass.bind("<Return>", handle_login)

    # ================= TAB 2: REGISTER =================
    reg_tab = ttk.Frame(notebook, padding="20 10 20 10")
    notebook.add(reg_tab, text="   Register   ")

    reg_fullname_var = tk.StringVar()
    reg_user_var = tk.StringVar()
    reg_role_var = tk.StringVar(value="Lecturer")
    reg_pass_var = tk.StringVar()
    reg_confirm_var = tk.StringVar()

    ttk.Label(reg_tab, text="Full Name:", font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 1))
    ttk.Entry(reg_tab, textvariable=reg_fullname_var, font=("Segoe UI", 9)).pack(fill="x", ipady=2)

    ttk.Label(reg_tab, text="Username:", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 1))
    ttk.Entry(reg_tab, textvariable=reg_user_var, font=("Segoe UI", 9)).pack(fill="x", ipady=2)

    ttk.Label(reg_tab, text="Role:", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 1))
    role_combo = ttk.Combobox(
        reg_tab,
        textvariable=reg_role_var,
        values=["Lecturer", "Academic Staff", "Department Admin"],
        state="readonly",
        font=("Segoe UI", 9),
    )
    role_combo.pack(fill="x", ipady=2)

    ttk.Label(reg_tab, text="Password (min 6 chars):", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 1))
    ttk.Entry(reg_tab, textvariable=reg_pass_var, show="*", font=("Segoe UI", 9)).pack(fill="x", ipady=2)

    ttk.Label(reg_tab, text="Confirm Password:", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 1))
    ttk.Entry(reg_tab, textvariable=reg_confirm_var, show="*", font=("Segoe UI", 9)).pack(fill="x", ipady=2)

    def handle_register():
        full_name = reg_fullname_var.get().strip()
        username = reg_user_var.get().strip()
        role = reg_role_var.get()
        password = reg_pass_var.get()
        confirm = reg_confirm_var.get()

        valid, msg = logic.validate_auth_inputs(username, password, full_name, confirm)
        if not valid:
            messagebox.showwarning("Validation Error", msg, parent=root)
            return

        ok, db_msg = database.register_user(username, full_name, role, password)
        if ok:
            messagebox.showinfo("Success", f"{db_msg}\nYou can now log in.", parent=root)
            login_user_var.set(username)
            login_pass_var.set("")
            reg_fullname_var.set("")
            reg_user_var.set("")
            reg_pass_var.set("")
            reg_confirm_var.set("")
            notebook.select(login_tab)
        else:
            messagebox.showerror("Registration Failed", db_msg, parent=root)

    ttk.Button(reg_tab, text="Create Account", command=handle_register).pack(fill="x", ipady=4, pady=(12, 0))

    root.mainloop()
