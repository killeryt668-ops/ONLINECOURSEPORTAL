import tkinter as tk
from tkinter import ttk, messagebox
import database

BG      = "#1e1e2e"
SIDEBAR = "#16213e"
ACCENT  = "#7c3aed"
FG      = "#e0e0f0"
SUBTLE  = "#888899"
HOVER   = "#2a2a3e"

class Dashboard:
    def __init__(self, root, user, on_logout):
        self.root      = root
        self.user      = user
        self.on_logout = on_logout
        self.root.title(f"Course Portal — {user['role']} Dashboard")
        self.root.geometry("1100x680")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self._build_ui()

    def _build_ui(self):
        # ── SIDEBAR ──────────────────────────────────────────
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="🎓", font=("Arial", 32), bg=SIDEBAR, fg=ACCENT).pack(pady=(28, 4))
        tk.Label(self.sidebar, text="Course Portal", font=("Arial", 13, "bold"),
                 bg=SIDEBAR, fg=FG).pack()
        tk.Frame(self.sidebar, bg=ACCENT, height=2).pack(fill="x", padx=16, pady=12)

        tk.Label(self.sidebar, text=f"👤 {self.user['name']}", font=("Arial", 11, "bold"),
                 bg=SIDEBAR, fg=FG, wraplength=180).pack(padx=12)
        tk.Label(self.sidebar, text=self.user["role"], font=("Arial", 10),
                 bg=SIDEBAR, fg=ACCENT).pack(pady=(2, 16))

        # Nav buttons based on role
        self.nav_buttons = {}
        nav_items = self._get_nav_items()
        for label, icon in nav_items:
            btn = tk.Button(self.sidebar, text=f"  {icon}  {label}",
                            font=("Arial", 11), bg=SIDEBAR, fg=FG,
                            relief="flat", anchor="w", cursor="hand2",
                            activebackground=ACCENT, activeforeground="white",
                            command=lambda l=label: self._show_page(l))
            btn.pack(fill="x", padx=8, pady=2, ipady=8)
            self.nav_buttons[label] = btn

        # Logout at bottom
        tk.Frame(self.sidebar, bg=ACCENT, height=2).pack(fill="x", padx=16, pady=12, side="bottom")
        tk.Button(self.sidebar, text="  🚪  Logout", font=("Arial", 11),
                  bg=SIDEBAR, fg="#ef4444", relief="flat", anchor="w",
                  cursor="hand2", command=self._logout).pack(
                  fill="x", padx=8, pady=2, ipady=8, side="bottom")

        # ── MAIN CONTENT ─────────────────────────────────────
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {}
        self._show_page(nav_items[0][0])

    def _get_nav_items(self):
        role = self.user["role"]
        if role == "Admin":
            return [("Dashboard", "🏠"), ("Manage Users", "👥"),
                    ("Manage Courses", "📚"), ("Reports", "📊")]
        elif role == "Instructor":
            return [("Dashboard", "🏠"), ("Manage Courses", "📚"), ("Enrollments", "📋")]
        else:  # Student
            return [("Dashboard", "🏠"), ("Browse & Enroll", "🔍"), ("My Progress", "📈")]

    def _show_page(self, name):
        # Highlight active button
        for lbl, btn in self.nav_buttons.items():
            btn.config(bg=ACCENT if lbl == name else SIDEBAR)

        # Clear content
        for w in self.content.winfo_children():
            w.destroy()

        if name == "Dashboard":
            self._home_page()
        elif name == "Manage Users":
            self._users_page()
        elif name == "Manage Courses":
            import course_management
            page = course_management.CourseManagement(self.content, self.user)
            page.pack(fill="both", expand=True)
        elif name == "Browse & Enroll":
            import enrollment
            page = enrollment.EnrollmentModule(self.content, self.user)
            page.pack(fill="both", expand=True)
        elif name in ("My Progress", "Enrollments"):
            self._progress_page()
        elif name == "Reports":
            import reports
            page = reports.ReportsModule(self.content, self.user)
            page.pack(fill="both", expand=True)

    def _home_page(self):
        tk.Label(self.content, text=f"Welcome back, {self.user['name']}! 👋",
                 font=("Arial", 20, "bold"), bg=BG, fg=FG).pack(anchor="w", padx=28, pady=(28, 4))
        tk.Label(self.content, text=f"Role: {self.user['role']}  |  Logged in",
                 font=("Arial", 11), bg=BG, fg=SUBTLE).pack(anchor="w", padx=28, pady=(0, 24))

        # Stats row
        s, c, e = database.get_report_summary()
        stats = [("👨‍🎓 Students", s, "#7c3aed"),
                 ("📚 Courses",    c, "#2563eb"),
                 ("📝 Enrollments",e, "#059669")]
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x", padx=28)
        for title, val, color in stats:
            f = tk.Frame(row, bg=color, padx=20, pady=18)
            f.pack(side="left", expand=True, fill="both", padx=8)
            tk.Label(f, text=title, font=("Arial", 11, "bold"), bg=color, fg="white").pack()
            tk.Label(f, text=str(val), font=("Arial", 26, "bold"), bg=color, fg="white").pack()

        tk.Label(self.content, text="Use the sidebar to navigate →",
                 font=("Arial", 11), bg=BG, fg=SUBTLE).pack(pady=28)

    def _users_page(self):
        from tkinter import ttk
        tk.Label(self.content, text="👥 Manage Users", font=("Arial", 16, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(16, 4))

        cols = ("ID", "Name", "Email", "Role")
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=16)
        style = ttk.Style()
        style.configure("Treeview", background="#2a2a3e", foreground=FG,
                         rowheight=28, fieldbackground="#2a2a3e", font=("Arial", 10))
        style.configure("Treeview.Heading", background=ACCENT,
                         foreground="white", font=("Arial", 10, "bold"))
        widths = [60, 180, 240, 100]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=20, pady=8)

        for u in database.get_all_users():
            tree.insert("", "end", iid=u["user_id"],
                        values=(u["user_id"], u["name"], u["email"], u["role"]))

        def delete_selected():
            sel = tree.selection()
            if not sel:
                return
            uid = int(sel[0])
            if uid == self.user["user_id"]:
                messagebox.showwarning("Cannot delete", "You cannot delete yourself.")
                return
            if messagebox.askyesno("Confirm", "Delete this user?"):
                database.delete_user(uid)
                tree.delete(sel[0])

        tk.Button(self.content, text="🗑 Delete Selected User", font=("Arial", 11),
                  bg="#ef4444", fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=delete_selected).pack(pady=8)

    def _progress_page(self):
        from tkinter import ttk
        tk.Label(self.content, text="📈 My Progress", font=("Arial", 16, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(16, 4))

        enrollments = database.get_student_enrollments(self.user["user_id"])
        total     = len(enrollments)
        completed = sum(1 for e in enrollments if e["status"] == "Completed")
        pct       = int((completed / total * 100) if total else 0)

        info = tk.Frame(self.content, bg="#2a2a3e", padx=20, pady=14)
        info.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(info, text=f"Total Enrolled: {total}   |   Completed: {completed}   |   Progress: {pct}%",
                 font=("Arial", 12, "bold"), bg="#2a2a3e", fg=FG).pack()

        # Progress bar
        pb_frame = tk.Frame(self.content, bg=BG)
        pb_frame.pack(fill="x", padx=20, pady=(0, 12))
        style = ttk.Style()
        style.configure("green.Horizontal.TProgressbar", troughcolor="#3a3a50",
                         background="#22c55e", thickness=18)
        pb = ttk.Progressbar(pb_frame, style="green.Horizontal.TProgressbar",
                              length=600, maximum=100, value=pct)
        pb.pack(fill="x")

        cols = ("Course", "Category", "Duration", "Instructor", "Date", "Status")
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=10)
        widths = [200, 110, 90, 140, 110, 90]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=20)
        for e in enrollments:
            tree.insert("", "end",
                        values=(e["course_name"], e["category"], e["duration"],
                                e["instructor_name"], e["enrollment_date"], e["status"]))

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.on_logout()
