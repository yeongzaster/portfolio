import json
import os
import re
import uuid
from functools import wraps

from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data.json")
UPLOAD_DIR = os.path.join(BASE, "static", "uploads")
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}

app = Flask(__name__)
# Change this (or set the SECRET_KEY environment variable) before going online.
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB uploads

# ---------------------------------------------------------------- data ----

DEFAULT_DATA = {
    "admin": {
        "username": "admin",
        "password_hash": generate_password_hash("admin123"),
    },
    "home": {
        "hero_title": "Personal Portfolio",
        "name": "Brianna Mei L. Halili",
        "tagline": "Connecting technology with possibilities.",
    },
    "about": {
        "photo": "",
        "senior_high": "",
        "intro": "I'm currently a 3rd year IT student studying at FEU Cavite that is "
                 "passionate about technology, creativity, and developing intuitive, "
                 "user-friendly digital solutions.",
        "elementary": "Hephzibah Praisers Academe",
        "secondary": "Maranatha Christian Academy of Imus and Philippine Christian "
                     "University - Dasmariñas, Cavite",
        "interests": "I'm interested in technology, computer systems and creating "
                     "user-friendly web experiences. I'm aspiring to build a career in "
                     "the IT industry where I can apply my knowledge, improve my "
                     "technical and creative skills, and gain experience while also "
                     "learning new technologies.",
        "goals": "My goal is to improve my skills, expand my knowledge on new "
                 "technologies and grow. I aim to gain important experiences, "
                 "strengthen my problem-solving and communication skills, and help on "
                 "projects while remaining adaptable, responsible, and committed to "
                 "lifelong learning.",
    },
    "skills": {
        "technical": ["Basic computer software setup",
                      "Operating system installation and configuration",
                      "Website development", "Basic system administration"],
        "soft": ["Responsibility and reliability", "Communication",
                 "Willingness to learn", "Teamwork and collaboration"],
        "languages": ["Python", "Java", "HTML", "CSS"],
        "other": ["Following instructions and procedures",
                  "Openness to feedback and improvement",
                  "Research and information gathering",
                  "Basic project coordination"],
    },
    "projects": [],
    "contact": {"email": "your-email@example.com",
                "extra_label": "Phone", "extra_value": ""},
}


def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    # You renamed the About page to "index": move that data back under "about"
    # so the file always uses one name.
    if "index" in data and "about" not in data:
        data["about"] = data.pop("index")
    # Fill in any missing About fields (e.g. photo, senior_high) with defaults.
    for key, value in DEFAULT_DATA["about"].items():
        data["about"].setdefault(key, value)
    return data


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_image(file):
    """Save an uploaded image and return its filename ('' if nothing valid)."""
    if not file or not file.filename:
        return ""
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED:
        flash("Image must be png, jpg, jpeg, gif or webp.", "error")
        return ""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    name = f"{uuid.uuid4().hex[:10]}_{secure_filename(file.filename)}"
    file.save(os.path.join(UPLOAD_DIR, name))
    return name


def clean_link(url):
    """Make sure a link starts with http:// or https://."""
    url = url.strip()
    if url and not url.lower().startswith(("http://", "https://")):
        url = "https://" + url
    return url


def lines(text):
    return [l.strip() for l in text.splitlines() if l.strip()]


@app.template_filter("as_link")
def as_link(value):
    """Return a clickable URL for web addresses, or '' for anything else (e.g. a phone number)."""
    value = (value or "").strip()
    if " " in value:
        return ""
    if value.lower().startswith(("http://", "https://")):
        return value
    if value.lower().startswith("www.") or re.match(r"^[\w-]+(\.[\w-]+)*\.[a-zA-Z]{2,}(/\S*)?$", value):
        return "https://" + value
    return ""


@app.context_processor
def inject_site():
    data = load_data()
    data["index"] = data["about"]  # alias: works if a template says site.index
    return {"site": data}


# ------------------------------------------------------------ public ----

@app.route("/")
def home():
    return render_template("home.html")


def about_page():
    # uses index.html if you renamed the file, otherwise about.html
    return render_template(["index.html", "about.html"])


app.add_url_rule("/about", "about", about_page)
app.add_url_rule("/index", "index", about_page)


@app.route("/skills")
def skills():
    return render_template("skills.html")


@app.route("/projects")
def projects():
    return render_template("projects.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


# ------------------------------------------------------------- admin ----

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        admin = load_data()["admin"]
        if (request.form["username"] == admin["username"]
                and check_password_hash(admin["password_hash"], request.form["password"])):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin")
@login_required
def admin():
    return render_template("admin.html")


@app.route("/admin/save/<section>", methods=["POST"])
@login_required
def save_section(section):
    data = load_data()
    f = request.form

    if section == "home":
        data["home"].update(hero_title=f["hero_title"], name=f["name"],
                            tagline=f["tagline"])
    elif section in ("about", "index"):
        for key in ("intro", "elementary", "secondary", "interests", "goals"):
            data["about"][key] = f[key]
        data["about"]["senior_high"] = f.get("senior_high", "")
        new_image = save_image(request.files.get("image"))
        if new_image:
            data["about"]["photo"] = new_image
    elif section == "skills":
        for key in ("technical", "soft", "languages", "other"):
            data["skills"][key] = lines(f[key])
    elif section == "contact":
        data["contact"]["email"] = f["email"]
        data["contact"]["extra_label"] = f.get("extra_label", "").strip()
        data["contact"]["extra_value"] = f.get("extra_value", "").strip()
    else:
        return redirect(url_for("admin"))

    save_data(data)
    flash("Saved.", "ok")
    return redirect(url_for("admin") + "#" + section)


@app.route("/admin/project/add", methods=["POST"])
@login_required
def add_project():
    data = load_data()
    data["projects"].append({
        "id": uuid.uuid4().hex[:8],
        "name": request.form["name"],
        "description": request.form["description"],
        "link": clean_link(request.form.get("link", "")),
        "image": save_image(request.files.get("image")),
    })
    save_data(data)
    flash("Project added.", "ok")
    return redirect(url_for("admin") + "#projects")


@app.route("/admin/project/<pid>/update", methods=["POST"])
@login_required
def update_project(pid):
    data = load_data()
    for p in data["projects"]:
        if p["id"] == pid:
            p["name"] = request.form["name"]
            p["description"] = request.form["description"]
            p["link"] = clean_link(request.form.get("link", ""))
            new_image = save_image(request.files.get("image"))
            if new_image:
                p["image"] = new_image
    save_data(data)
    flash("Project updated.", "ok")
    return redirect(url_for("admin") + "#projects")


@app.route("/admin/project/<pid>/delete", methods=["POST"])
@login_required
def delete_project(pid):
    data = load_data()
    data["projects"] = [p for p in data["projects"] if p["id"] != pid]
    save_data(data)
    flash("Project deleted.", "ok")
    return redirect(url_for("admin") + "#projects")


@app.route("/admin/password", methods=["POST"])
@login_required
def change_password():
    data = load_data()
    f = request.form
    if not check_password_hash(data["admin"]["password_hash"], f["current"]):
        flash("Current password is wrong.", "error")
    elif len(f["new"]) < 6 or f["new"] != f["confirm"]:
        flash("New passwords must match and be at least 6 characters.", "error")
    else:
        data["admin"]["username"] = f["username"] or data["admin"]["username"]
        data["admin"]["password_hash"] = generate_password_hash(f["new"])
        save_data(data)
        flash("Login details updated.", "ok")
    return redirect(url_for("admin") + "#account")


if __name__ == "__main__":
    load_data()  # creates data.json on first run
    app.run(debug=True)