import tkinter as tk
from tkinter import messagebox
import database

BG      = "#1e1e2e"
CARD    = "#2a2a3e"
ACCENT  = "#7c3aed"
BTN_FG  = "#ffffff"
ENTRY_BG= "#3a3a50"
FG      = "#e0e0f0"
SUBTLE  = "#888899"

class RegisterWindow:
    def __init__(self, root, on_back=None):
        self.root    = root
        self.on_back = on_back
        self.root.title("Register — Course Portal")
        self.root.geometry("460x620")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        tk.Label(self.root, text="Create Account", font=("Arial", 20, "bold"),
                 bg=BG, fg=FG).pack(pady=(36, 4))
        tk.Label(self.root, text="Join the Course Portal today", font=("Arial", 11),
                 bg=BG, fg=SUBTLE).pack(pady=(0, 20))

        card = tk.Frame(self.root, bg=CARD, padx=36, pady=28)
        card.pack(padx=40, fill="x")

        fields = [("Full Name", False), ("Email", False), ("Password", True), ("Confirm Password", True)]
        self.vars = {}
        for label, hide in fields:
            tk.Label(card, text=label, font=("Arial", 10, "bold"),
                     bg=CARD, fg=FG, anchor="w").pack(fill="x")
            var = tk.StringVar()
            self.vars[label] = var
            tk.Entry(card, textvariable=var, show="●" if hide else "",
                     font=("Arial", 12), bg=ENTRY_BG, fg=FG,
                     insertbackground=FG, relief="flat", bd=6).pack(fill="x", pady=(4, 12))

        tk.Label(card, text="Role", font=("Arial", 10, "bold"),
                 bg=CARD, fg=FG, anchor="w").pack(fill="x")
        self.role_var = tk.StringVar(value="Student")
        role_frame = tk.Frame(card, bg=CARD)
        role_frame.pack(fill="x", pady=(4, 16))
        for role in ("Student", "Instructor"):
            tk.Radiobutton(role_frame, text=role, variable=self.role_var, value=role,
                           bg=CARD, fg=FG, selectcolor=ACCENT,
                           activebackground=CARD, font=("Arial", 11)).pack(side="left", padx=8)

        tk.Button(card, text="Register", font=("Arial", 12, "bold"),
                  bg=ACCENT, fg=BTN_FG, relief="flat", cursor="hand2",
                  padx=10, pady=10, command=self._register).pack(fill="x")

        tk.Button(self.root, text="← Back to Login", font=("Arial", 10),
                  bg=BG, fg=ACCENT, relief="flat", cursor="hand2",
                  command=self._back).pack(pady=16)

    def _register(self):
        name     = self.vars["Full Name"].get().strip()
        email    = self.vars["Email"].get().strip()
        password = self.vars["Password"].get().strip()
        confirm  = self.vars["Confirm Password"].get().strip()
        role     = self.role_var.get()

        if not all([name, email, password, confirm]):
            messagebox.showwarning("Missing Fields", "Please fill in all fields.")
            return
        if password != confirm:
            messagebox.showerror("Password Mismatch", "Passwords do not match.")
            return
        if len(password) < 6:
            messagebox.showerror("Weak Password", "Password must be at least 6 characters.")
            return

        success, msg = database.register_user(name, email, password, role)
        if success:
            messagebox.showinfo("Success", msg)
            self._back()
        else:
            messagebox.showerror("Error", msg)

    def _back(self):
        if self.on_back:
            self.on_back()
        else:
            self.root.destroy()
