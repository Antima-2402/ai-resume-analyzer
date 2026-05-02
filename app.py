from flask import Flask, render_template, request
import PyPDF2
import sqlite3
from reportlab.pdfgen import canvas

app = Flask(__name__)

# ================= DATABASE =================

conn = sqlite3.connect("users.db", check_same_thread=False)

cursor = conn.cursor()

# USERS TABLE

cursor.execute("""

CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT,

    email TEXT,

    password TEXT

)

""")

conn.commit()

# RESUME HISTORY TABLE

cursor.execute("""

CREATE TABLE IF NOT EXISTS resume_history(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    score TEXT,

    skills TEXT

)

""")

conn.commit()


# ================= PDF TEXT EXTRACTION =================

def extract_text_from_pdf(file):

    reader = PyPDF2.PdfReader(file)

    text = ""

    for page in reader.pages:

        extracted = page.extract_text()

        if extracted:

            text += extracted

    return text


# ================= HOME PAGE =================

@app.route("/", methods=["GET", "POST"])

def index():

    result = None

    found_skills = []

    missing_skills = []

    suggestion = ""

    recommendations = []

    if request.method == "POST":

        file = request.files["resume"]

        text = extract_text_from_pdf(file)

        # JOB DESCRIPTION

        job_description = request.form["job_description"]

        # CUSTOM SKILLS

        custom_skills = request.form["custom_skills"]

        # DEFAULT SKILLS

        keywords = [

            "python",
            "java",
            "c",
            "c++",
            "html",
            "css",
            "javascript",
            "react",
            "node.js",
            "express",
            "mongodb",
            "sql",
            "mysql",
            "flask",
            "django",
            "machine learning",
            "data science",
            "ai",
            "aws",
            "docker",
            "git",
            "github",
            "api",
            "firebase",
            "php",
            "bootstrap"

        ]

        # ADD CUSTOM SKILLS

        custom_list = custom_skills.lower().split(",")

        for skill in custom_list:

            skill = skill.strip()

            if skill not in keywords and skill != "":

                keywords.append(skill)

        # JOB REQUIRED SKILLS

        job_keywords = []

        for word in keywords:

            if word.lower() in job_description.lower():

                job_keywords.append(word)

        # MATCHING

        for word in job_keywords:

            if word.lower() in text.lower():

                found_skills.append(word)

            else:

                missing_skills.append(word)

        # SCORE

        if len(job_keywords) > 0:

            score = int(
                (len(found_skills) / len(job_keywords)) * 100
            )

        else:

            score = 0

        result = f"{score}/100"

        # SAVE HISTORY

        skills_text = ", ".join(found_skills)

        cursor.execute(

            "INSERT INTO resume_history(score, skills) VALUES(?,?)",

            (result, skills_text)

        )

        conn.commit()

        # SUGGESTION

        if score < 50:

            suggestion = "Add more required skills based on the Job Description."

        else:

            suggestion = "Great! Your resume matches the Job Description well."

        # RECOMMENDATIONS

        for skill in missing_skills:

            if skill == "python":

                recommendations.append(
                    "Learn Python Programming"
                )

            elif skill == "sql":

                recommendations.append(
                    "Practice SQL Queries and Database"
                )

            elif skill == "flask":

                recommendations.append(
                    "Build Flask Backend Projects"
                )

            elif skill == "javascript":

                recommendations.append(
                    "Improve JavaScript Concepts"
                )

            elif skill == "java":

                recommendations.append(
                    "Practice Java and OOPs"
                )

            else:

                recommendations.append(
                    f"Improve knowledge of {skill}"
                )

    return render_template(
        "index.html",
        result=result,
        skills=found_skills,
        missing=missing_skills,
        suggestion=suggestion,
        recommendations=recommendations
    )


# ================= LOGIN PAGE =================

@app.route("/login", methods=["GET", "POST"])

def login():

    if request.method == "POST":

        username = request.form.get("username")

        password = request.form.get("password")

        cursor.execute(

            "SELECT * FROM users WHERE username=? AND password=?",

            (username, password)

        )

        user = cursor.fetchone()

        if user:

            cursor.execute(

                "SELECT score, skills FROM resume_history"

            )

            history = cursor.fetchall()

            return render_template(
                "dashboard.html",
                username=username,
                history=history
            )

        else:

            return "❌ Invalid Username or Password"

    return render_template("login.html")


# ================= SIGNUP PAGE =================

@app.route("/signup", methods=["GET", "POST"])

def signup():

    if request.method == "POST":

        username = request.form["username"]

        email = request.form["email"]

        password = request.form["password"]

        cursor.execute(

            "INSERT INTO users(username,email,password) VALUES(?,?,?)",

            (username, email, password)

        )

        conn.commit()

        return "✅ Signup Successful!"

    return render_template("signup.html")


# ================= DOWNLOAD REPORT =================

@app.route("/download_report")

def download_report():

    c = canvas.Canvas("resume_report.pdf")

    c.setFont("Helvetica-Bold", 18)

    c.drawString(170, 800, "AI Resume Analyzer Report")

    c.setFont("Helvetica", 14)

    c.drawString(50, 750, "Resume Analysis Completed Successfully")

    c.drawString(50, 700, "Generated by AI Resume Analyzer")

    c.save()

    return "✅ PDF Report Generated!"


# ================= LOGOUT =================

@app.route("/logout")

def logout():

    return render_template("login.html")


# ================= RUN APP =================

if __name__ == "__main__":

    app.run(debug=True)