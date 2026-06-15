import tkinter as tk
import database
import login
import dashboard

def main():
    # Initialize DB first
    database.initialize_db()

    root = tk.Tk()
    root.title("Online Course Management Portal")

    def on_login_success(user):
        """Called when login is successful — open dashboard"""
        for widget in root.winfo_children():
            widget.destroy()
        root.geometry("1100x680")
        dashboard.Dashboard(root, user, on_logout=lambda: restart_login())

    def restart_login():
        """Called on logout — go back to login screen"""
        for widget in root.winfo_children():
            widget.destroy()
        root.geometry("460x540")
        login.LoginWindow(root, on_success=on_login_success)

    # Start with login
    login.LoginWindow(root, on_success=on_login_success)
    root.mainloop()

if __name__ == "__main__":
    main()
