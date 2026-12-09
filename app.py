from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_from_directory
import sqlite3, os
from datetime import datetime
from werkzeug.utils import secure_filename

BASE_DIR=os.path.dirname(os.path.abspath(__file__))
DB_PATH=os.path.join(BASE_DIR,"skillbridge.db")
UPLOAD_DIR=os.path.join(BASE_DIR,"uploads")
os.makedirs(UPLOAD_DIR,exist_ok=True)
ALLOWED_VIDEO={"mp4","webm","ogg","mov"}
ALLOWED_MEDIA={"webm","ogg","mp4"}
app=Flask(__name__); app.secret_key="skillbridge-local-development"
app.config["MAX_CONTENT_LENGTH"]=500*1024*1024

def db():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS student(id INTEGER PRIMARY KEY CHECK(id=1),name TEXT, college TEXT,branch TEXT,year TEXT,goal TEXT,cgpa TEXT,skills TEXT,graduation_year TEXT,preferred_role TEXT,preferred_location TEXT);
        CREATE TABLE IF NOT EXISTS results(id INTEGER PRIMARY KEY AUTOINCREMENT,category TEXT,score INTEGER,total INTEGER,created_at TEXT);
        CREATE TABLE IF NOT EXISTS practice(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT,prompt TEXT,response TEXT,feedback TEXT,media_file TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,category TEXT,description TEXT,filename TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS internships(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,company TEXT,location TEXT,link TEXT,description TEXT,created_at TEXT);
        INSERT OR IGNORE INTO student(id,name,college,branch,year,goal,cgpa,skills,graduation_year,preferred_role,preferred_location) VALUES(1,'Meghana','Your College','Computer Science','2nd Year','Software Developer','','','','','');
        """)
        # Safe schema migration for databases created by earlier project versions.
        existing={row['name'] for row in c.execute('PRAGMA table_info(student)').fetchall()}
        for column in ('cgpa','skills','graduation_year','preferred_role','preferred_location'):
            if column not in existing: c.execute(f'ALTER TABLE student ADD COLUMN {column} TEXT')
        if c.execute("SELECT COUNT(*) FROM results").fetchone()[0]==0:
            for cat,score in [("Aptitude",78),("Technical",84),("Communication",72),("Problem Solving",88)]:
                c.execute("INSERT INTO results(category,score,total,created_at) VALUES(?,?,100,?)",(cat,score,datetime.now().isoformat(timespec="minutes")))
        if c.execute("SELECT COUNT(*) FROM courses").fetchone()[0]==0:
            c.execute("INSERT INTO courses(title,category,description,filename,created_at) VALUES(?,?,?,?,?)",
                      ("Python Programming: Getting Started","Programming","A starter course. Upload lesson videos from the Course Manager to add learning content.","",datetime.now().isoformat(timespec="minutes")))

QUESTIONS={
"aptitude":[("A train travels 120 km in 2 hours. Average speed?",["40 km/h","50 km/h","60 km/h","80 km/h"],2),("What is 25% of 240?",["40","50","60","80"],2),("Next number: 2, 6, 12, 20, 30, __",["36","40","42","44"],2),("5 workers finish in 12 days. 10 workers take?",["3","6","10","24"],1),("10% discount on ₹800. Selling price?",["₹700","₹710","₹720","₹740"],2)],
"technical":[("Which data structure follows FIFO?",["Stack","Queue","Tree","Graph"],1),("Which keyword creates a class in Python?",["function","define","class","struct"],2),("Binary search time complexity?",["O(n)","O(log n)","O(n²)","O(1)"],1),("Which SQL command retrieves data?",["GET","OPEN","SELECT","FETCHALL"],2),("Which is not an OOP principle?",["Encapsulation","Inheritance","Compilation","Polymorphism"],2)]}
def dashboard_data():
    with db() as c:
        s=c.execute("SELECT * FROM student WHERE id=1").fetchone()
        rows=c.execute("SELECT category,score,total FROM results ORDER BY id DESC").fetchall()
        latest={}
        for r in rows: latest.setdefault(r["category"],round(100*r["score"]/max(r["total"],1)))
        practice=c.execute("SELECT COUNT(*) FROM practice").fetchone()[0]
        course_count=c.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
        internship_count=c.execute("SELECT COUNT(*) FROM internships").fetchone()[0]
    avg=round(sum(latest.values())/len(latest)) if latest else 0
    return s,latest,avg,practice,course_count,internship_count

@app.route("/")
def index():
    s,skills,readiness,practices,course_count,internship_count=dashboard_data()
    return render_template("index.html",student=s,skills=skills,readiness=readiness,practices=practices,course_count=course_count,internship_count=internship_count)
@app.route("/profile",methods=["GET","POST"])
def profile():
    if request.method=="POST":
        d=request.form
        with db() as c:
            c.execute("UPDATE student SET name=?,college=?,branch=?,year=?,goal=?,cgpa=?,skills=?,graduation_year=?,preferred_role=?,preferred_location=? WHERE id=1",(d.get("name","" ).strip(),d.get("college","" ).strip(),d.get("branch","" ).strip(),d.get("year","" ).strip(),d.get("goal","" ).strip(),d.get("cgpa","" ).strip(),d.get("skills","" ).strip(),d.get("graduation_year","" ).strip(),d.get("preferred_role","" ).strip(),d.get("preferred_location","" ).strip()))
        flash("Your student profile has been saved and synced with internship eligibility."); return redirect(url_for("profile"))
    with db() as c:s=c.execute("SELECT * FROM student WHERE id=1").fetchone()
    return render_template("profile.html",student=s)

@app.route("/assessment/<kind>")
def assessment(kind):
    if kind not in QUESTIONS:return redirect(url_for("index"))
    return render_template("assessment.html",kind=kind.title(),questions=[{"question":q,"options":o} for q,o,a in QUESTIONS[kind]])
@app.route("/api/assessment/<kind>",methods=["POST"])
def submit_assessment(kind):
    if kind not in QUESTIONS:return jsonify(error="Unknown assessment"),404
    answers=(request.json or {}).get("answers",[]); qs=QUESTIONS[kind]
    correct=sum(1 for i,(_,_,a) in enumerate(qs) if i<len(answers) and answers[i]==a); score=round(correct/len(qs)*100)
    with db() as c:c.execute("INSERT INTO results(category,score,total,created_at) VALUES(?,?,100,?)",(kind.title(),score,datetime.now().isoformat(timespec="minutes")))
    return jsonify(score=score,correct=correct,total=len(qs),message="Excellent work!" if score>=80 else "Review the concepts and try again.")

@app.route("/practice/<kind>")
def practice(kind):
    prompts={"interview":("AI Mock Interview","Tell me about yourself and one project you are proud of."),"communication":("Communication Practice","Explain a technical concept you recently learned as if speaking to a first-year student."),"group-discussion":("Group Discussion","Does artificial intelligence create more opportunities than challenges for students?")}
    if kind not in prompts:return redirect(url_for("index"))
    title,prompt=prompts[kind]
    return render_template("practice.html",kind=kind,title=title,prompt=prompt)
@app.route("/api/practice",methods=["POST"])
def practice_submit():
    d=request.json or {}; response=(d.get("response") or "").strip(); prompt=d.get("prompt",""); kind=d.get("kind","practice")
    words=len(response.split()); structure=any(x in response.lower() for x in ["first","because","for example","finally","therefore","in conclusion"])
    score=min(95,55+min(words,80)//4+(10 if structure else 0)) if words>=20 else 45
    feedback=("Good detail. Keep your answer structured and support points with examples." if score>=75 else "Expand your response with a clear opening, supporting points and a short conclusion.")
    with db() as c:c.execute("INSERT INTO practice(kind,prompt,response,feedback,created_at) VALUES(?,?,?,?,?)",(kind,prompt,response,feedback,datetime.now().isoformat(timespec="minutes")))
    return jsonify(score=score,feedback=feedback,word_count=words,note="Automated text-structure feedback, not a human or expert evaluation.")

@app.route("/api/recording",methods=["POST"])
def save_recording():
    if "recording" not in request.files:return jsonify(error="No recording received"),400
    f=request.files["recording"]; ext=(f.filename.rsplit(".",1)[-1].lower() if "." in f.filename else "webm")
    if ext not in ALLOWED_MEDIA:return jsonify(error="Unsupported recording format"),400
    name=secure_filename(f"practice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}")
    f.save(os.path.join(UPLOAD_DIR,name))
    with db() as c:c.execute("INSERT INTO practice(kind,prompt,response,feedback,media_file,created_at) VALUES(?,?,?,?,?,?)",("camera-voice","Recorded camera and microphone practice","", "Recording saved for review.",name,datetime.now().isoformat(timespec="minutes")))
    return jsonify(message="Recording saved on this computer.",filename=name)

@app.route("/courses")
def courses():
    with db() as c: rows=c.execute("SELECT * FROM courses ORDER BY id DESC").fetchall()
    return render_template("courses.html",courses=rows)
@app.route("/courses/upload",methods=["POST"])
def upload_course():
    f=request.files.get("video"); title=request.form.get("title","").strip()
    if not title or not f or not f.filename:flash("Add a course title and choose a video.");return redirect(url_for("courses"))
    ext=f.filename.rsplit(".",1)[-1].lower()
    if ext not in ALLOWED_VIDEO:flash("Please upload MP4, WEBM, OGG or MOV.");return redirect(url_for("courses"))
    filename=secure_filename(datetime.now().strftime("%Y%m%d%H%M%S_")+f.filename);f.save(os.path.join(UPLOAD_DIR,filename))
    with db() as c:c.execute("INSERT INTO courses(title,category,description,filename,created_at) VALUES(?,?,?,?,?)",(title,request.form.get("category","Programming"),request.form.get("description",""),filename,datetime.now().isoformat(timespec="minutes")))
    flash("Course video uploaded successfully.");return redirect(url_for("courses"))
@app.route("/uploads/<path:filename>")
def uploaded_file(filename):return send_from_directory(UPLOAD_DIR,filename)

@app.route("/roadmap")
def roadmap():
    s,skills,readiness,*_=dashboard_data()
    # Rules-based guidance explicitly derived from latest saved scores.
    weakest=sorted(skills.items(),key=lambda x:x[1])[:2]
    recs=[]
    for name,score in weakest:
        if name.lower()=="aptitude": recs.append(("Aptitude foundations","Practise 10 quantitative and logical reasoning questions daily.",score))
        elif name.lower()=="technical": recs.append(("Technical fundamentals","Revise data structures, OOP and SQL, then complete a small coding task.",score))
        elif name.lower()=="communication": recs.append(("Communication practice","Record a 2-minute explanation daily and review clarity and structure.",score))
        else: recs.append(("Problem-solving routine","Solve one problem daily and write down your approach before coding.",score))
    if not recs:recs=[("Start with a baseline","Complete aptitude and technical assessments to personalize your roadmap.",0)]
    return render_template("roadmap.html",student=s,skills=skills,readiness=readiness,recommendations=recs)
@app.route("/internships")
def internships():
    with db() as c:
        rows=c.execute("SELECT * FROM internships ORDER BY id DESC").fetchall()
        student=c.execute("SELECT * FROM student WHERE id=1").fetchone()
    profile_skills=[x.strip() for x in (student["skills"] or "").replace(";",",").split(",") if x.strip()]
    eligibility=[]
    for opportunity in rows:
        details=" ".join(str(opportunity[k] or "") for k in ("title","description","company")).lower()
        matched=[skill for skill in profile_skills if skill.lower() in details]
        eligibility.append({"id":opportunity["id"],"matched":matched,"count":len(matched),"review":"Potential skill match" if matched else "Review requirements"})
    eligibility_by_id={item["id"]:item for item in eligibility}
    return render_template("internships.html",opportunities=rows,student=student,eligibility=eligibility_by_id,profile_skills=profile_skills)
@app.route("/internships/add",methods=["POST"])
def add_internship():
    d=request.form
    if not d.get("title") or not d.get("company"):flash("Title and company are required.");return redirect(url_for("internships"))
    with db() as c:c.execute("INSERT INTO internships(title,company,location,link,description,created_at) VALUES(?,?,?,?,?,?)",(d.get("title"),d.get("company"),d.get("location"),d.get("link"),d.get("description"),datetime.now().isoformat(timespec="minutes")))
    flash("New internship added and shown at the top.");return redirect(url_for("internships"))
@app.route("/analytics")
def analytics():
    with db() as c:rows=c.execute("SELECT category,score,total,created_at FROM results ORDER BY id DESC LIMIT 30").fetchall()
    return render_template("analytics.html",rows=rows)
@app.route("/api/summary")
def summary():
    s,skills,readiness,p,c,i=dashboard_data()
    return jsonify(readiness=readiness,skills=skills,practice_sessions=p,courses=c,internships=i)
init_db()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )