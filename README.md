# 🎓 Online Course Management Portal

A desktop application built with **Python Tkinter + SQLite**

---

## 📁 Folder Structure (Run files in this order)

```
OnlineCoursePortal/
│
├── main.py               ← RUN THIS FILE to start the app
├── database.py           ← DB setup & all queries
├── login.py              ← Login window
├── register.py           ← Registration window
├── dashboard.py          ← Main dashboard (all roles)
├── course_management.py  ← Add/Edit/Delete courses
├── enrollment.py         ← Browse & enroll in courses
├── reports.py            ← Admin analytics
│
├── database/
│   └── portal.db         ← Auto-created on first run
│
└── README.md
```

---

## ▶️ How to Run

```bash
python main.py
```

---

## 🔑 Default Admin Login

| Field    | Value               |
|----------|---------------------|
| Email    | admin@portal.com    |
| Password | admin123            |

---

## 👥 User Roles

| Role       | Permissions                                      |
|------------|--------------------------------------------------|
| Admin      | Manage users, courses, view all reports          |
| Instructor | Add/edit/delete courses, view enrollments        |
| Student    | Browse courses, enroll, track progress           |

---

## 📦 Requirements

Install dependencies with:

```bash
pip install pillow pandas
```

> `tkinter` and `sqlite3` are built into Python — no install needed.

---

## 🛠️ Tech Stack

- **Frontend:** Python Tkinter
- **Backend:** Python
- **Database:** SQLite (auto-created)
