from flask import Blueprint, render_template, redirect

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home():
    return redirect("/login")


@pages_bp.route("/login")
def login_page():
    return render_template("login.html")


@pages_bp.route("/register")
def register_page():
    return render_template("register.html")


@pages_bp.route("/student")
def student_page():
    return render_template("student.html")


@pages_bp.route("/exam/<int:exam_id>")
def exam_page(exam_id):
    return render_template("exam.html", exam_id=exam_id)


@pages_bp.route("/teacher")
def teacher_page():
    return render_template("placeholder.html")
