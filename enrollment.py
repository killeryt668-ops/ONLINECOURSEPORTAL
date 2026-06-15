import tkinter as tk
from tkinter import ttk, messagebox
import database

BG     = "#1e1e2e"
CARD   = "#2a2a3e"
ACCENT = "#7c3aed"
FG     = "#e0e0f0"
SUBTLE = "#888899"
ENTRY_BG = "#3a3a50"
GREEN  = "#22c55e"

class EnrollmentModule(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG)
        self.user = user
        self._build_ui()
        self._load_available()
        self._load_my_courses()

    def _build_ui(self):
        tk.Label(self, text="📖 Browse & Enroll in Courses", font=("Arial", 16, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(16, 4))

        # Search bar
        sf = tk.Frame(self, bg=BG)
        sf.pack(fill="x", padx=20, pady=(0, 10))
        tk.Label(sf, text="Search:", font=("Arial", 11), bg=BG, fg=FG).pack(side="left")
        self.search_var = tk.StringVar()
        tk.Entry(sf, textvariable=self.search_var, font=("Arial", 11),
                 bg=ENTRY_BG, fg=FG, insertbackground=FG,
                 relief="flat", bd=4, width=30).pack(side="left", padx=8)
        tk.Button(sf, text="🔍 Search", font=("Arial", 10), bg=ACCENT, fg="white",
                  relief="flat", cursor="hand2", padx=10, pady=4,
                  command=self._search).pack(side="left")
        tk.Button(sf, text="Reset", font=("Arial", 10), bg=SUBTLE, fg="white",
                  relief="flat", cursor="hand2", padx=10, pady=4,
                  command=self._reset_search).pack(side="left", padx=6)

        # Available courses table
        tk.Label(self, text="Available Courses", font=("Arial", 12, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(4, 4))

        cols = ("ID", "Course Name", "Category", "Duration", "Instructor")
        self.avail_tree = ttk.Treeview(self, columns=cols, show="headings", height=7)
        self._style_tree(self.avail_tree)
        widths = [50, 220, 120, 100, 150]
        for col, w in zip(cols, widths):
            self.avail_tree.heading(col, text=col)
            self.avail_tree.column(col, width=w, anchor="center")
        self.avail_tree.pack(fill="x", padx=20)

        tk.Button(self, text="✅ Enroll in Selected Course", font=("Arial", 11, "bold"),
                  bg=GREEN, fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._enroll).pack(pady=10)

        # My enrolled courses
        tk.Label(self, text="My Courses & Progress", font=("Arial", 12, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(8, 4))

        my_cols = ("Enroll ID", "Course Name", "Category", "Duration", "Instructor", "Date", "Status")
        self.my_tree = ttk.Treeview(self, columns=my_cols, show="headings", height=6)
        self._style_tree(self.my_tree)
        my_widths = [70, 180, 100, 80, 130, 100, 90]
        for col, w in zip(my_cols, my_widths):
            self.my_tree.heading(col, text=col)
            self.my_tree.column(col, width=w, anchor="center")
        self.my_tree.pack(fill="x", padx=20, pady=(0, 8))

        tk.Button(self, text="🏆 Mark as Completed", font=("Arial", 11),
                  bg="#f59e0b", fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._mark_complete).pack()

    def _style_tree(self, tree):
        style = ttk.Style()
        style.configure("Treeview", background=CARD, foreground=FG,
                         rowheight=26, fieldbackground=CARD, font=("Arial", 10))
        style.configure("Treeview.Heading", background=ACCENT,
                         foreground="white", font=("Arial", 10, "bold"))

    def _load_available(self):
        for row in self.avail_tree.get_children():
            self.avail_tree.delete(row)
        for c in database.get_all_courses():
            self.avail_tree.insert("", "end", iid=c["course_id"],
                                   values=(c["course_id"], c["course_name"],
                                           c["category"], c["duration"], c["instructor_name"]))

    def _load_my_courses(self):
        for row in self.my_tree.get_children():
            self.my_tree.delete(row)
        for e in database.get_student_enrollments(self.user["user_id"]):
            tag = "done" if e["status"] == "Completed" else ""
            self.my_tree.insert("", "end", iid=e["enrollment_id"],
                                values=(e["enrollment_id"], e["course_name"],
                                        e["category"], e["duration"],
                                        e["instructor_name"], e["enrollment_date"], e["status"]),
                                tags=(tag,))
        self.my_tree.tag_configure("done", foreground="#22c55e")

    def _search(self):
        keyword = self.search_var.get().strip()
        for row in self.avail_tree.get_children():
            self.avail_tree.delete(row)
        for c in database.search_courses(keyword):
            self.avail_tree.insert("", "end", iid=c["course_id"],
                                   values=(c["course_id"], c["course_name"],
                                           c["category"], c["duration"], c["instructor_name"]))

    def _reset_search(self):
        self.search_var.set("")
        self._load_available()

    def _enroll(self):
        sel = self.avail_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a course to enroll.")
            return
        course_id = int(sel[0])
        ok, msg = database.enroll_student(self.user["user_id"], course_id)
        if ok:
            messagebox.showinfo("Enrolled!", msg)
            self._load_my_courses()
        else:
            messagebox.showwarning("Notice", msg)

    def _mark_complete(self):
        sel = self.my_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a course from My Courses.")
            return
        enrollment_id = int(sel[0])
        database.mark_completed(enrollment_id)
        self._load_my_courses()
        messagebox.showinfo("Great job!", "Course marked as completed! 🏆")
