"""
Student Information System - Flask web app.

The routes below handle HTTP requests and render pages. They do NOT contain
any SQL: every data operation goes through `repo`, a StudentRepository
(see repositories/student_repository.py -> Repository Pattern).
"""
import os
import socket

import psycopg2
from flask import Flask, flash, redirect, render_template, request, url_for

from models import Student
from repositories import (InMemoryStudentRepository, PostgresStudentRepository,
                          StudentRepository)

app = Flask(__name__)
# Configuration comes from environment variables (set in .env / compose.yaml)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")


def build_repository() -> StudentRepository:
    """Pick the repository implementation from the STORAGE env variable."""
    if os.environ.get("STORAGE", "postgres") == "memory":
        return InMemoryStudentRepository()
    dsn = (
        f"host={os.environ.get('DB_HOST', 'db')} "
        f"port={os.environ.get('DB_PORT', '5432')} "
        f"dbname={os.environ['POSTGRES_DB']} "
        f"user={os.environ['POSTGRES_USER']} "
        f"password={os.environ['POSTGRES_PASSWORD']}"
    )
    return PostgresStudentRepository(dsn)


repo: StudentRepository = build_repository()

COURSES = ["BSIT", "BSCS", "BSIS", "BSEMC"]


def student_from_form(form, student_id=None) -> Student:
    return Student(
        id=student_id,
        student_no=form["student_no"].strip(),
        first_name=form["first_name"].strip(),
        last_name=form["last_name"].strip(),
        email=form["email"].strip(),
        course=form["course"],
        year_level=int(form["year_level"]),
    )


@app.context_processor
def inject_info():
    return {"container_id": socket.gethostname(),
            "storage": type(repo).__name__}


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    students = repo.get_all(search)
    return render_template("index.html", students=students, search=search,
                           total=repo.count())


@app.route("/students/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        try:
            student = repo.add(student_from_form(request.form))
            flash(f"Added {student.full_name}.", "success")
            return redirect(url_for("index"))
        except psycopg2.errors.UniqueViolation:
            flash("That student number or email already exists.", "error")
    return render_template("form.html", student=None, courses=COURSES)


@app.route("/students/<int:student_id>")
def view(student_id):
    student = repo.get(student_id)
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("index"))
    return render_template("view.html", student=student)


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit(student_id):
    student = repo.get(student_id)
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        try:
            repo.update(student_from_form(request.form, student_id))
            flash("Student updated.", "success")
            return redirect(url_for("view", student_id=student_id))
        except psycopg2.errors.UniqueViolation:
            flash("That student number or email already exists.", "error")
    return render_template("form.html", student=student, courses=COURSES)


@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete(student_id):
    repo.delete(student_id)
    flash("Student deleted.", "success")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Used to prove the web container can reach the database container."""
    return {"status": "ok", "students": repo.count(), "storage": type(repo).__name__}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("APP_PORT", 5000)), debug=True)
