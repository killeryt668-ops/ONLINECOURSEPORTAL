import tkinter as tk
from tkinter import ttk, messagebox
import database

BG     = "#1e1e2e"
CARD   = "#2a2a3e"
ACCENT = "#7c3aed"
FG     = "#e0e0f0"
SUBTLE = "#888899"
ENTRY_BG = "#3a3a50"
RED    = "#ef4444"
GREEN  = "#22c55e"

class CourseManagement(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG)
        self.user = user
        self._build_ui()
        self._load_courses()

    def _build_ui(self):
        # Title
        tk.Label(self, text="📚 Course Management", font=("Arial", 16, "bold"),
                 bg=BG, fg=FG).pack(anchor="w", padx=20, pady=(16, 4))
        tk.Label(self, text="Add, edit or remove courses from the portal",
                 font=("Arial", 10), bg=BG, fg=SUBTLE).pack(anchor="w", padx=20, pady=(0, 12))

        # Form
        form = tk.Frame(self, bg=CARD, padx=20, pady=16)
        form.pack(fill="x", padx=20, pady=(0, 12))

        labels = ["Course Name", "Description", "Category", "Duration", "Instructor Name"]
        self.form_vars = {}
        for i, lbl in enumerate(labels):
            tk.Label(form, text=lbl, font=("Arial", 10, "bold"),
                     bg=CARD, fg=FG).grid(row=i, column=0, sticky="w", pady=4, padx=(0, 12))
            var = tk.StringVar()
            self.form_vars[lbl] = var
            tk.Entry(form, textvariable=var, font=("Arial", 11),
                     bg=ENTRY_BG, fg=FG, insertbackground=FG,
                     relief="flat", bd=4, width=36).grid(row=i, column=1, sticky="ew", pady=4)

        btn_frame = tk.Frame(form, bg=CARD)
        btn_frame.grid(row=len(labels), column=0, columnspan=2, pady=(12, 0))
        tk.Button(btn_frame, text="➕ Add Course", font=("Arial", 11, "bold"),
                  bg=ACCENT, fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._add_course).pack(side="left", padx=4)
        tk.Button(btn_frame, text="✏️ Update Selected", font=("Arial", 11),
                  bg="#2563eb", fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._update_course).pack(side="left", padx=4)
        tk.Button(btn_frame, text="🗑 Delete Selected", font=("Arial", 11),
                  bg=RED, fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._delete_course).pack(side="left", padx=4)
        tk.Button(btn_frame, text="🔄 Clear", font=("Arial", 11),
                  bg=SUBTLE, fg="white", relief="flat", cursor="hand2",
                  padx=14, pady=6, command=self._clear_form).pack(side="left", padx=4)

        # Table
        cols = ("ID", "Course Name", "Category", "Duration", "Instructor")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        style = ttk.Style()
        style.configure("Treeview", background=CARD, foreground=FG,
                         rowheight=28, fieldbackground=CARD, font=("Arial", 10))
        style.configure("Treeview.Heading", background=ACCENT, foreground="white",
                         font=("Arial", 10, "bold"))
        widths = [50, 200, 120, 100, 150]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        sb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

    def _load_courses(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for c in database.get_all_courses():
            self.tree.insert("", "end", iid=c["course_id"],
                             values=(c["course_id"], c["course_name"],
                                     c["category"], c["duration"], c["instructor_name"]))

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        course_id = int(sel[0])
        for c in database.get_all_courses():
            if c["course_id"] == course_id:
                self.form_vars["Course Name"].set(c["course_name"])
                self.form_vars["Description"].set(c["description"] or "")
                self.form_vars["Category"].set(c["category"] or "")
                self.form_vars["Duration"].set(c["duration"] or "")
                self.form_vars["Instructor Name"].set(c["instructor_name"] or "")
                self._selected_id = course_id
                break

    def _add_course(self):
        vals = {k: v.get().strip() for k, v in self.form_vars.items()}
        if not vals["Course Name"]:
            messagebox.showwarning("Missing", "Course Name is required.")
            return
        database.add_course(vals["Course Name"], vals["Description"],
                            vals["Category"], vals["Duration"], vals["Instructor Name"])
        self._clear_form()
        self._load_courses()
        messagebox.showinfo("Success", "Course added!")

    def _update_course(self):
        if not hasattr(self, "_selected_id"):
            messagebox.showwarning("Select", "Please select a course to update.")
            return
        vals = {k: v.get().strip() for k, v in self.form_vars.items()}
        database.update_course(self._selected_id, vals["Course Name"], vals["Description"],
                               vals["Category"], vals["Duration"], vals["Instructor Name"])
        self._clear_form()
        self._load_courses()
        messagebox.showinfo("Updated", "Course updated successfully!")

    def _delete_course(self):
        if not hasattr(self, "_selected_id"):
            messagebox.showwarning("Select", "Please select a course to delete.")
            return
        if messagebox.askyesno("Confirm", "Delete this course?"):
            database.delete_course(self._selected_id)
            self._clear_form()
            self._load_courses()

    def _clear_form(self):
        for var in self.form_vars.values():
            var.set("")
        if hasattr(self, "_selected_id"):
            del self._selected_id
