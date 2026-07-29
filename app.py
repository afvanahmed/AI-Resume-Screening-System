

from csv import reader
from importlib.metadata import files
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from flask import Flask, render_template, request, redirect
import psycopg2
import PyPDF2
import os
app = Flask(__name__)



# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="resume_screening",
        user="postgres",
        password="afvan@123",
        port="5432"
    )


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")
# ---------------- JOB PAGE ----------------

@app.route("/job")
def job():
    return render_template("job_description.html")


# ---------------- UPLOAD PAGE ----------------

@app.route("/upload")
def upload():
    return render_template("upload_resume.html")
# ---------------- ABOUT PAGE ----------------
@app.route("/about")
def about():
    return render_template("about.html")

# ---------------- JOB PAGE ----------------

@app.route("/upload_resume", methods=["POST"])
def upload_resume():

    if "resumes" not in request.files:
        return "No files selected."

    files = request.files.getlist("resumes")

    if len(files) == 0:
        return "No files selected."

    results = []

    # Fetch latest Job Description
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT job_description, required_skills
    FROM job_description
    ORDER BY job_id DESC
    LIMIT 1
    """)

    result = cur.fetchone()
    
    job_text = result[0]
    required_skills = result[1]
    print("Required Skills:", required_skills)
    

    cur.close()
    conn.close()

    results = []

    # Process every uploaded resume
    for file in files:

        file_path = os.path.join("uploads", file.filename)
        file.save(file_path)

        resume_text = ""

        with open(file_path, "rb") as pdf:

            reader = PyPDF2.PdfReader(pdf)

            for page in reader.pages:
                text = page.extract_text()

                if text:
                    resume_text += text

        vectorizer = TfidfVectorizer()

        vectors = vectorizer.fit_transform([resume_text, job_text])

        similarity = cosine_similarity(vectors[0:1], vectors[1:2])

        matched_skills = []
        missing_skills = []

        # Check skills
        resume_lower = resume_text.lower()

        for skill in required_skills.split(","):

            skill = skill.strip().lower()

            if skill and skill in resume_lower:
                matched_skills.append(skill.title())
            else:
                missing_skills.append(skill.title())
        print("Matched:", matched_skills)
        print("Missing:", missing_skills)
        # NOW calculate the score
        skill_score = (len(matched_skills) / len(required_skills.split(","))) * 100

        tfidf_score = similarity[0][0] * 100

        match_percentage = (skill_score * 0.7) + (tfidf_score * 0.3)
           




        # Save this resume's result
        results.append({
            "filename": file.filename,
            "match_percentage": round(match_percentage, 2),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills
            })
        

    # Sort after ALL resumes are processed
    results = sorted(results, key=lambda x: x["match_percentage"], reverse=True)        

    return render_template(
        "result.html",
        results=results
    )       

# ---------------- SAVE JOB ----------------

@app.route("/save_job", methods=["POST"])
def save_job():

    job_title = request.form["job_title"]
    company = request.form["company"]
    location = request.form["location"]
    experience = request.form["experience"]
    skills = request.form["skills"]
    description = request.form["description"]

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO job_description
        (
            job_title,
            company_name,
            location,
            experience,
            required_skills,
            job_description
        )
        VALUES (%s,%s,%s,%s,%s,%s)
    """,    
    (
        job_title,
        company,
        location,
        experience,
        skills,
        description
    ))

    conn.commit()

   

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)


    
