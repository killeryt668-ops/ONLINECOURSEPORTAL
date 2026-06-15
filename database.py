import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "portal.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT NOT NULL,
            email     TEXT UNIQUE NOT NULL,
            password  TEXT NOT NULL,
            role      TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name     TEXT NOT NULL,
            description     TEXT,
            category        TEXT,
            duration        TEXT,
            instructor_name TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id      INTEGER,
            course_id       INTEGER,
            enrollment_date TEXT,
            status          TEXT DEFAULT 'Enrolled',
            FOREIGN KEY (student_id) REFERENCES users(user_id),
            FOREIGN KEY (course_id)  REFERENCES courses(course_id)
        )
    """)

    # Default admin account
    cursor.execute("SELECT * FROM users WHERE email = 'admin@portal.com'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            ("Admin", "admin@gmail.com", hash_password("admin123"), "Admin")
        )

    conn.commit()
    conn.close()

# ── USER FUNCTIONS ──────────────────────────────────────────
def register_user(name, email, password, role):
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (name, email, hash_password(password), role)
        )
        conn.commit()
        conn.close()
        return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Email already registered."

def login_user(email, password):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ? AND password = ?",
        (email, hash_password(password))
    ).fetchone()
    conn.close()
    return dict(user) if user else None

def get_all_users():
    conn = get_connection()
    users = conn.execute("SELECT user_id, name, email, role FROM users").fetchall()
    conn.close()
    return [dict(u) for u in users]

def delete_user(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

# ── COURSE FUNCTIONS ─────────────────────────────────────────
def add_course(name, desc, category, duration, instructor):
    conn = get_connection()
    conn.execute(
        "INSERT INTO courses (course_name, description, category, duration, instructor_name) VALUES (?,?,?,?,?)",
        (name, desc, category, duration, instructor)
    )
    conn.commit()
    conn.close()

def get_all_courses():
    conn = get_connection()
    courses = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return [dict(c) for c in courses]

def update_course(course_id, name, desc, category, duration, instructor):
    conn = get_connection()
    conn.execute(
        "UPDATE courses SET course_name=?, description=?, category=?, duration=?, instructor_name=? WHERE course_id=?",
        (name, desc, category, duration, instructor, course_id)
    )
    conn.commit()
    conn.close()

def delete_course(course_id):
    conn = get_connection()
    conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
    conn.commit()
    conn.close()

def search_courses(keyword):
    conn = get_connection()
    courses = conn.execute(
        "SELECT * FROM courses WHERE course_name LIKE ? OR category LIKE ?",
        (f"%{keyword}%", f"%{keyword}%")
    ).fetchall()
    conn.close()
    return [dict(c) for c in courses]

# ── ENROLLMENT FUNCTIONS ─────────────────────────────────────
def enroll_student(student_id, course_id):
    from datetime import date
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM enrollments WHERE student_id=? AND course_id=?",
        (student_id, course_id)
    ).fetchone()
    if existing:
        conn.close()
        return False, "Already enrolled in this course."
    conn.execute(
        "INSERT INTO enrollments (student_id, course_id, enrollment_date, status) VALUES (?,?,?,?)",
        (student_id, course_id, str(date.today()), "Enrolled")
    )
    conn.commit()
    conn.close()
    return True, "Enrolled successfully!"

def get_student_enrollments(student_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.enrollment_id, c.course_name, c.category, c.duration,
               c.instructor_name, e.enrollment_date, e.status
        FROM enrollments e
        JOIN courses c ON e.course_id = c.course_id
        WHERE e.student_id = ?
    """, (student_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def mark_completed(enrollment_id):
    conn = get_connection()
    conn.execute(
        "UPDATE enrollments SET status='Completed' WHERE enrollment_id=?",
        (enrollment_id,)
    )
    conn.commit()
    conn.close()

def get_all_enrollments():
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.enrollment_id, u.name AS student_name, c.course_name,
               e.enrollment_date, e.status
        FROM enrollments e
        JOIN users u ON e.student_id = u.user_id
        JOIN courses c ON e.course_id = c.course_id
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── REPORT FUNCTIONS ──────────────────────────────────────────
def get_report_summary():
    conn = get_connection()
    total_students  = conn.execute("SELECT COUNT(*) FROM users WHERE role='Student'").fetchone()[0]
    total_courses   = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    total_enrollments = conn.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0]
    conn.close()
    return total_students, total_courses, total_enrollments

def get_course_wise_report():
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.course_name,
               COUNT(e.enrollment_id) AS total_enrolled,
               SUM(CASE WHEN e.status='Completed' THEN 1 ELSE 0 END) AS completed
        FROM courses c
        LEFT JOIN enrollments e ON c.course_id = e.course_id
        GROUP BY c.course_id
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]
