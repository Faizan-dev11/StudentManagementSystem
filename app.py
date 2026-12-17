
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "student-management-secret-key"

DATABASE = "students.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", students=students)


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()

    if not name or not email or not course:
        flash("All fields are required.", "danger")
        return redirect(url_for("index"))

    conn = get_db_connection()

    try:
        conn.execute(
            "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
            (name, email, course)
        )
        conn.commit()
        flash("Student added successfully!", "success")
    except sqlite3.IntegrityError:
        flash("This email is already registered.", "danger")
    finally:
        conn.close()

    return redirect(url_for("index"))


@app.route("/edit/<int:student_id>", methods=["POST"])
def edit_student(student_id):
    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()

    if not name or not email or not course:
        flash("All fields are required.", "danger")
        return redirect(url_for("index"))

    conn = get_db_connection()

    try:
        conn.execute(
            """UPDATE students
               SET name = ?, email = ?, course = ?
               WHERE id = ?""",
            (name, email, course, student_id)
        )
        conn.commit()
        flash("Student updated successfully!", "success")
    except sqlite3.IntegrityError:
        flash("This email is already registered.", "danger")
    finally:
        conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )
    conn.commit()
    conn.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=True)
