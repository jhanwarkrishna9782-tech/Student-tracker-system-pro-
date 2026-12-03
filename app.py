from flask import Flask, render_template, request, redirect, send_from_directory
import sqlite3
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/add", methods=["POST"])
def add_student():

    name = request.form["name"]
    branch = request.form["branch"]
    skills = request.form["skills"]
    email = request.form["email"]
    phone = request.form["phone"]
    college = request.form["college"]
    year = request.form["year"]

    file = request.files["resume"]
    filename = file.filename
    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    conn = sqlite3.connect("database.db")

    conn.execute(
        "INSERT INTO students (name,branch,skills,email,phone,college,year,resume) VALUES (?,?,?,?,?,?,?,?)",
        (name, branch, skills, email, phone, college, year, filename),
    )

    conn.commit()
    conn.close()

    return redirect("/students")


@app.route("/students")
def students():

    skill = request.args.get("skill")

    conn = sqlite3.connect("database.db")

    if skill:
        students = conn.execute(
            "SELECT * FROM students WHERE skills LIKE ?", ("%"+skill+"%",)
        ).fetchall()
    else:
        students = conn.execute("SELECT * FROM students").fetchall()

    conn.close()

    return render_template("students.html", students=students)


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("database.db")
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/students")


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)