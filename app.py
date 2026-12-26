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
<style>
body{font-family:Arial;background:#eaf2ff;margin:0}
nav{background:#0b3a85;padding:12px;text-align:center}
nav a{color:white;margin:10px}
h1{background:#1455c0;color:white;padding:20px;margin:0;text-align:center}
form,.box{background:white;max-width:500px;margin:20px auto;padding:20px;border-radius:10px}
select,input[type=number]{width:100%;padding:8px;margin:5px 0 12px}
button{background:#1455c0;color:white;border:0;padding:12px;width:100%;margin-top:15px}
</style>
<nav><a href="/home">Home</a><a href="/">Skills Test</a><a href="/about">About</a><a href="/contact">Contact</a></nav>
"""

PAGE = STYLE + """
<h1>Career Path Recommendation</h1>
{% if jobs %}<div class="box"><h2>Your top careers</h2>
{% for job, gap in jobs %}<h3>{{ job }}</h3>
{% if gap %}<ul>{% for s in gap %}<li><b>{{ s.replace('_',' ') }}</b>: {{ roadmap[s] }}</li>{% endfor %}</ul>
{% else %}<p>No major skill gap</p>{% endif %}{% endfor %}</div>{% endif %}
<form method="post">
Degree <select name="degree_level">
<option>Bachelor</option><option>Master</option><option>PhD</option></select>
Field <select name="field_of_study">
<option>Data Science</option><option>Computer Science</option><option>Software Engineering</option>
<option>Cybersecurity</option><option>AI</option></select>
GPA (out of 4) <input type="number" name="gpa" min="0" max="4" step="0.01" required>
Years of experience <input type="number" name="years_experience" min="0" max="8" required>
<h3>Tick your skills</h3>
{% for s in skills %}<label><input type="checkbox" name="{{ s }}"> {{ s.replace('_',' ') }}</label><br>{% endfor %}
<h3>Rate yourself (1 to 5)</h3>
{% for s in soft %}{{ s.replace('_',' ') }} <input type="number" name="{{ s }}" min="1" max="5" required>{% endfor %}
<button>Show my careers</button>
</form>
"""

def simple_page(title, text):
    return STYLE + f'<h1>{title}</h1><div class="box">{text}</div>'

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
    return simple_page("Welcome", "Find the career that matches your skills. Click Skills Test to begin.")

@app.route("/about")
def about():
    return simple_page("About", "This project uses a Random Forest model to recommend careers, show skill gaps and give a learning roadmap.")

@app.route("/contact")
def contact():
    return simple_page("Contact", "Name: Your Name<br>Email: yourname@example.com")

if __name__ == "__main__": app.run(host="0.0.0.0")
