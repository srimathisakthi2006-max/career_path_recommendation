import joblib
import pandas as pd
from flask import Flask, request, render_template_string

app = Flask(__name__)
model, columns = joblib.load("model.pkl")
data = pd.read_csv("dataset.csv")

ROADMAP = {
    "python": "Basics, then functions and lists, then a small project",
    "java": "Basics, then OOP, then a library management project",
    "c_cpp": "Basics, then pointers and classes, then data structures",
    "sql": "SELECT queries, then joins, then a database project",
    "machine_learning": "Statistics, then scikit-learn, then a prediction project",
    "data_analysis": "Excel, then pandas and charts, then analyse a dataset",
    "cloud_computing": "Cloud basics, then a free tier account, then host a website",
    "cybersecurity": "Networking basics, then security concepts, then practice labs",
    "web_development": "HTML and CSS, then JavaScript, then a Flask website",
    "devops": "Git, then Linux, then Docker and CI/CD",
    "networking": "IP and DNS, then routing, then network practice tools",
}
skills = list(ROADMAP)
soft = ["communication", "leadership", "problem_solving", "teamwork", "adaptability"]

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{font-family:Poppins,Arial,sans-serif;background:#f4f6fb;color:#1f2a44;margin:0;line-height:1.6}
nav{background:#101a33;padding:14px;display:flex;justify-content:center;flex-wrap:wrap;gap:6px}
nav a{color:white;text-decoration:none;padding:6px 14px;border-radius:20px}
nav a:hover{background:#0f9d8a}
header{background:linear-gradient(135deg,#101a33,#0f7f86);color:white;text-align:center;padding:48px 20px 80px}
header h1{margin:0;font-size:2rem}
header p{margin:8px 0 0;opacity:.85}
form,.box{background:white;max-width:640px;margin:20px auto;padding:28px;border-radius:18px;box-shadow:0 10px 30px rgba(16,26,51,.1)}
header+form,header+.box{margin-top:-45px}
select,input[type=number]{width:100%;padding:11px;margin:4px 0 14px;border:1px solid #d5dbe8;border-radius:10px;font:inherit}
.chips{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.chips label{border:1px solid #d5dbe8;border-radius:10px;padding:9px 12px;text-transform:capitalize}
input[type=checkbox]{accent-color:#0f9d8a}
button,.btn{display:block;width:100%;background:#f5a623;color:#101a33;border:0;border-radius:30px;padding:14px;margin-top:18px;font:600 1rem Poppins,Arial,sans-serif;text-align:center;text-decoration:none;cursor:pointer}
.card{border-left:6px solid #0f9d8a;background:#f4f6fb;border-radius:10px;padding:4px 18px;margin:14px 0}
.card:first-of-type{border-color:#f5a623}
footer{text-align:center;padding:24px;color:#6b7590;font-size:.85rem}
</style>
<nav><a href="/home">Home</a><a href="/">Skills Test</a><a href="/about">About</a><a href="/contact">Contact</a></nav>
"""

PAGE = STYLE + """
<header><h1>Career Path Recommendation</h1><p>Discover your career, find your skill gap and follow your roadmap</p></header>
{% if jobs %}<div class="box"><h2>Your top careers</h2>
{% for job, gap in jobs %}<div class="card"><h3>#{{ loop.index }} {{ job }}</h3>
{% if gap %}<ul>{% for s in gap %}<li><b>{{ s.replace('_',' ') }}</b>: {{ roadmap[s] }}</li>{% endfor %}</ul>
{% else %}<p>No major skill gap</p>{% endif %}</div>{% endfor %}</div>{% endif %}
<form method="post">
Degree <select name="degree_level">
<option>Bachelor</option><option>Master</option><option>PhD</option></select>
Field <select name="field_of_study">
<option>Data Science</option><option>Computer Science</option><option>Software Engineering</option>
<option>Cybersecurity</option><option>AI</option></select>
GPA (out of 4) <input type="number" name="gpa" min="0" max="4" step="0.01" required>
Years of experience <input type="number" name="years_experience" min="0" max="8" required>
<h3>Tick your skills</h3>
<div class="chips">{% for s in skills %}<label><input type="checkbox" name="{{ s }}"> {{ s.replace('_',' ') }}</label>{% endfor %}</div>
<h3>Rate yourself (1 to 5)</h3>
{% for s in soft %}{{ s.replace('_',' ').title() }} <input type="number" name="{{ s }}" min="1" max="5" required>{% endfor %}
<button>Show my careers</button>
</form>
"""

def simple_page(title, text):
    return STYLE + f'<header><h1>{title}</h1></header><div class="box">{text}</div><footer>Final Year Project - BCA Data Science</footer>'

@app.route("/", methods=["GET", "POST"])
def skills_test():
    jobs = None
    if request.method == "POST":
        f = request.form
        row = {"gpa": float(f["gpa"]), "years_experience": int(f["years_experience"])}
        for s in skills:
            row[s] = 1 if s in f else 0
        for s in soft:
            row[s] = int(f[s])
        row["degree_level_" + f["degree_level"]] = 1
        row["field_of_study_" + f["field_of_study"]] = 1
        X = pd.DataFrame([row]).reindex(columns=columns, fill_value=0)
        chances = model.predict_proba(X)[0]
        jobs = []
        for i in chances.argsort()[::-1][:3]:
            job = model.classes_[i]
            share = data[data["recommended_job_1"] == job][skills].mean()
            gap = [s for s in skills if share[s] >= 0.6 and row[s] == 0]
            jobs.append((job, gap))
    return render_template_string(PAGE, jobs=jobs, skills=skills, soft=soft, roadmap=ROADMAP)

@app.route("/home")
def welcome():
    return simple_page("Find Your Career Path", """<p>Answer a few questions about your education and skills.</p>
<div class="card"><h3>1. Career match</h3><p>See your top three careers.</p></div>
<div class="card"><h3>2. Skill gap</h3><p>Know which skills you still need.</p></div>
<div class="card"><h3>3. Roadmap</h3><p>Follow clear steps to learn them.</p></div>
<a class="btn" href="/">Start the Skills Test</a>""")

@app.route("/about")
def about():
    return simple_page("About", "This project uses a Random Forest model to recommend careers, show skill gaps and give a learning roadmap.")

@app.route("/contact")
def contact():
    return simple_page("Contact", "Name: Your Name<br>Email: yourname@example.com")

if __name__ == "__main__": app.run(host="0.0.0.0")
