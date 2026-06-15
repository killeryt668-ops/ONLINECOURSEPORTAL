import tkinter as tk
from tkinter import ttk, messagebox
import database

BG     = "#1e1e2e"
CARD   = "#2a2a3e"
ACCENT = "#7c3aed"
FG     = "#e0e0f0"
SUBTLE = "#888899"
GREEN  = "#22c55e"

class ReportsModule(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG)
        self.user = user
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        tk.Label(self, text="📊 Analytics & Reports", font=("Arial", 16, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(16, 4))
        tk.Label(self, text="Overview of portal activity",
                 font=("Arial", 10), bg=BG, fg=SUBTLE).pack(anchor="w", padx=20, pady=(0, 14))

        # Summary cards
        self.summary_frame = tk.Frame(self, bg=BG)
        self.summary_frame.pack(fill="x", padx=20, pady=(0, 16))

        self.card_labels = {}
        cards = [
            ("👨‍🎓 Total Students", "students", "#7c3aed"),
            ("📚 Total Courses",   "courses",  "#2563eb"),
            ("📝 Total Enrollments","enrollments","#059669"),
        ]
        for title, key, color in cards:
            f = tk.Frame(self.summary_frame, bg=color, padx=20, pady=16)
            f.pack(side="left", expand=True, fill="both", padx=6)
            tk.Label(f, text=title, font=("Arial", 11, "bold"),
                     bg=color, fg="white").pack()
            lbl = tk.Label(f, text="0", font=("Arial", 28, "bold"), bg=color, fg="white")
            lbl.pack()
            self.card_labels[key] = lbl

        # Course-wise report table
        tk.Label(self, text="Course-wise Enrollment Report", font=("Arial", 12, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(8, 4))

        cols = ("Course Name", "Total Enrolled", "Completed")
        self.report_tree = ttk.Treeview(self, columns=cols, show="headings", height=8)
        style = ttk.Style()
        style.configure("Treeview", background=CARD, foreground=FG,
                         rowheight=28, fieldbackground=CARD, font=("Arial", 10))
        style.configure("Treeview.Heading", background=ACCENT,
                         foreground="white", font=("Arial", 10, "bold"))
        for col in cols:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=200, anchor="center")
        self.report_tree.pack(fill="x", padx=20, pady=(0, 12))

        # All enrollments
        tk.Label(self, text="All Enrollments", font=("Arial", 12, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(4, 4))
        all_cols = ("ID", "Student", "Course", "Date", "Status")
        self.all_tree = ttk.Treeview(self, columns=all_cols, show="headings", height=6)
        widths = [50, 160, 200, 110, 90]
        for col, w in zip(all_cols, widths):
            self.all_tree.heading(col, text=col)
            self.all_tree.column(col, width=w, anchor="center")
        self.all_tree.pack(fill="x", padx=20, pady=(0, 8))

        btn_frame = tk.Frame(self, bg=BG)
        btn_frame.pack(pady=6)
        tk.Button(btn_frame, text="🔄 Refresh", font=("Arial", 11),
                  bg=ACCENT, fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._load_data).pack(side="left", padx=6)
        tk.Button(btn_frame, text="📥 Export to CSV", font=("Arial", 11),
                  bg="#059669", fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._export_csv).pack(side="left", padx=6)

    def _load_data(self):
        students, courses, enrollments = database.get_report_summary()
        self.card_labels["students"].config(text=str(students))
        self.card_labels["courses"].config(text=str(courses))
        self.card_labels["enrollments"].config(text=str(enrollments))

        for row in self.report_tree.get_children():
            self.report_tree.delete(row)
        for r in database.get_course_wise_report():
            self.report_tree.insert("", "end",
                                    values=(r["course_name"], r["total_enrolled"], r["completed"]))

        for row in self.all_tree.get_children():
            self.all_tree.delete(row)
        for e in database.get_all_enrollments():
            self.all_tree.insert("", "end",
                                 values=(e["enrollment_id"], e["student_name"],
                                         e["course_name"], e["enrollment_date"], e["status"]))

    def _export_csv(self):
        try:
            import csv, os
            path = os.path.join(os.path.dirname(__file__), "enrollment_report.csv")
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Student", "Course", "Date", "Status"])
                for e in database.get_all_enrollments():
                    writer.writerow([e["enrollment_id"], e["student_name"],
                                     e["course_name"], e["enrollment_date"], e["status"]])
            messagebox.showinfo("Exported!", f"Report saved to:\n{path}")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))
