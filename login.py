import tkinter as tk
from tkinter import messagebox, ttk
import database

BG      = "#1e1e2e"
CARD    = "#2a2a3e"
ACCENT  = "#7c3aed"
BTN_FG  = "#ffffff"
ENTRY_BG= "#3a3a50"
FG      = "#e0e0f0"
SUBTLE  = "#888899"

class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.root.title("Online Course Portal — Login")
        self.root.geometry("460x540")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        # Header
        tk.Label(self.root, text="🎓", font=("Arial", 42), bg=BG, fg=ACCENT).pack(pady=(40, 4))
        tk.Label(self.root, text="Course Portal", font=("Arial", 22, "bold"), bg=BG, fg=FG).pack()
        tk.Label(self.root, text="Sign in to continue", font=("Arial", 11), bg=BG, fg=SUBTLE).pack(pady=(2, 24))

        # Card frame
        card = tk.Frame(self.root, bg=CARD, padx=36, pady=32)
        card.pack(padx=40, fill="x")

        tk.Label(card, text="Email", font=("Arial", 10, "bold"), bg=CARD, fg=FG, anchor="w").pack(fill="x")
        self.email_var = tk.StringVar()
        tk.Entry(card, textvariable=self.email_var, font=("Arial", 12),
                 bg=ENTRY_BG, fg=FG, insertbackground=FG, relief="flat",
                 bd=6).pack(fill="x", pady=(4, 14))

        tk.Label(card, text="Password", font=("Arial", 10, "bold"), bg=CARD, fg=FG, anchor="w").pack(fill="x")
        self.pass_var = tk.StringVar()
        tk.Entry(card, textvariable=self.pass_var, show="●", font=("Arial", 12),
                 bg=ENTRY_BG, fg=FG, insertbackground=FG, relief="flat",
                 bd=6).pack(fill="x", pady=(4, 20))

        tk.Button(card, text="Login", font=("Arial", 12, "bold"),
                  bg=ACCENT, fg=BTN_FG, relief="flat", cursor="hand2",
                  padx=10, pady=10, command=self._login).pack(fill="x")

        tk.Label(self.root, text="Don't have an account?", font=("Arial", 10),
                 bg=BG, fg=SUBTLE).pack(pady=(18, 2))
        tk.Button(self.root, text="Register here", font=("Arial", 10, "underline"),
                  bg=BG, fg=ACCENT, relief="flat", cursor="hand2",
                  command=self._open_register).pack()

    def _login(self):
        email    = self.email_var.get().strip()
        password = self.pass_var.get().strip()
        if not email or not password:
            messagebox.showwarning("Missing Fields", "Please enter email and password.")
            return
        user = database.login_user(email, password)
        if user:
            self.on_success(user)
        else:
            messagebox.showerror("Login Failed", "Invalid email or password.")

    def _open_register(self):
        import register
        self.root.withdraw()
        reg_win = tk.Toplevel(self.root)
        register.RegisterWindow(reg_win, on_back=lambda: (reg_win.destroy(), self.root.deiconify()))
