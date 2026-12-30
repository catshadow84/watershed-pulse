from datetime import date
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required
from scoring import evaluate_site

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///watershed.db")


@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password")
        if not username:
            return apology("must provide username", 403)
        if not password:
            return apology("must provide password", 403)

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return apology("invalid username and/or password", 403)

        session["user_id"] = rows[0]["id"]
        flash("Logged in.")
        return redirect("/")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("must provide username", 400)
        if not password or not confirmation:
            return apology("must provide password and confirmation", 400)
        if password != confirmation:
            return apology("passwords do not match", 400)

        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                generate_password_hash(password),
            )
        except ValueError:
            return apology("username already exists", 400)

        session["user_id"] = user_id
        flash("Registered!")
        return redirect("/")
    return render_template("register.html")


@app.route("/")
@login_required
def index():
    sites = db.execute("SELECT id, name, lat, lon, demo_note FROM sites ORDER BY name")
    enriched_sites = []
    for site in sites:
        readings = db.execute(
            "SELECT reading_date, score, source_label FROM readings WHERE site_id = ? ORDER BY reading_date DESC LIMIT 1",
            site["id"],
        )
        latest_reading = readings[0] if readings else None
        reports = db.execute(
            "SELECT observed_date, green_water, bad_smell, dead_fish, notes FROM reports WHERE site_id = ? ORDER BY observed_date DESC",
            site["id"],
        )
        result = evaluate_site(latest_reading, reports)
        enriched_sites.append({**site, **result})
    return render_template("index.html", sites=enriched_sites)


@app.route("/site/<int:site_id>")
@login_required
def site_detail(site_id):
    rows = db.execute(
        "SELECT id, name, lat, lon, demo_note FROM sites WHERE id = ?",
        site_id,
    )
    if not rows:
        return apology("site not found", 404)
    site = rows[0]

    readings = db.execute(
        "SELECT reading_date, score, source_label FROM readings WHERE site_id = ? ORDER BY reading_date DESC LIMIT 1",
        site_id,
    )
    latest_reading = readings[0] if readings else None
    reports = db.execute(
        """
        SELECT r.observed_date, r.green_water, r.bad_smell, r.dead_fish, r.notes, u.username
        FROM reports r
        JOIN users u ON u.id = r.user_id
        WHERE r.site_id = ?
        ORDER BY r.observed_date DESC
        """,
        site_id,
    )
    result = evaluate_site(latest_reading, reports)
    return render_template(
        "site.html",
        site=site,
        latest_reading=latest_reading,
        reports=reports,
        result=result,
        today=date.today().isoformat(),
    )


@app.route("/site/<int:site_id>/report", methods=["POST"])
@login_required
def submit_report(site_id):
    rows = db.execute("SELECT id FROM sites WHERE id = ?", site_id)
    if not rows:
        return apology("site not found", 404)

    observed_date = (request.form.get("observed_date") or "").strip()
    try:
        observed = date.fromisoformat(observed_date)
    except ValueError:
        return apology("invalid date", 400)
    if observed > date.today():
        return apology("date cannot be in the future", 400)

    green_water = 1 if request.form.get("green_water") else 0
    bad_smell = 1 if request.form.get("bad_smell") else 0
    dead_fish = 1 if request.form.get("dead_fish") else 0
    notes = (request.form.get("notes") or "").strip()

    db.execute(
        """
        INSERT INTO reports (site_id, user_id, observed_date, green_water, bad_smell, dead_fish, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        site_id,
        session["user_id"],
        observed.isoformat(),
        green_water,
        bad_smell,
        dead_fish,
        notes,
    )
    flash("Report submitted.")
    return redirect(f"/site/{site_id}")
