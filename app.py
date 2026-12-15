from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date, timedelta

app = Flask(__name__)
DB = "reminders.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    with open("schema.sql", "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


def is_due(last_service_date_str, interval_months):
    if not last_service_date_str:
        return False, None
    try:
        last = date.fromisoformat(last_service_date_str)
    except ValueError:
        return False, None
    due_date = last + timedelta(days=int(interval_months * 30.44))
    return date.today() >= due_date, due_date


@app.route("/")
def index():
    conn = get_db()
    rows = conn.execute("""
        SELECT v.id, v.brand, v.model, v.year, v.last_service_date,
               v.interval_months, v.last_service_km,
               c.name, c.phone, c.suburb
        FROM vehicles v
        JOIN customers c ON c.id = v.customer_id
        ORDER BY v.last_service_date
    """).fetchall()

    recently_reminded = {
        r["vehicle_id"]
        for r in conn.execute(
            "SELECT vehicle_id FROM reminders WHERE sent_on >= date('now', '-30 days')"
        ).fetchall()
    }
    conn.close()

    due_list = []
    for r in rows:
        due, due_date = is_due(r["last_service_date"], r["interval_months"])
        if due and r["id"] not in recently_reminded:
            due_list.append({**dict(r), "due_date": due_date.isoformat()})

    return render_template("index.html", due_list=due_list)


@app.route("/add", methods=["GET", "POST"])
def add_customer():
    if request.method == "POST":
        conn = get_db()

        raw_phone = request.form["phone"].strip().replace(" ", "").replace("-", "")
        if raw_phone.startswith("0"):
            raw_phone = "27" + raw_phone[1:]
        elif not raw_phone.startswith("27"):
            raw_phone = "27" + raw_phone

        cur = conn.execute(
            "INSERT INTO customers (name, phone, suburb) VALUES (?, ?, ?)",
            (
                request.form["name"].strip(),
                raw_phone,
                request.form.get("suburb", "").strip(),
            ),
        )
        cid = cur.lastrowid

        conn.execute("""
            INSERT INTO vehicles
            (customer_id, brand, model, year, vin_last6, last_service_date,
             last_service_km, interval_months, interval_km)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            cid,
            request.form["brand"],
            request.form["model"].strip(),
            int(request.form["year"]) if request.form.get("year") else None,
            request.form.get("vin_last6", "").strip(),
            request.form["last_service_date"],
            int(request.form["last_service_km"]) if request.form.get("last_service_km") else None,
            int(request.form.get("interval_months") or 12),
            int(request.form.get("interval_km") or 10000),
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    return render_template("add_customer.html")


@app.route("/mark_sent/<int:vehicle_id>")
def mark_sent(vehicle_id):
    conn = get_db()
    conn.execute("INSERT INTO reminders (vehicle_id) VALUES (?)", (vehicle_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/all")
def all_customers():
    conn = get_db()
    rows = conn.execute("""
        SELECT v.id, v.brand, v.model, v.year, v.last_service_date,
               v.interval_months, c.name, c.phone, c.suburb
        FROM vehicles v
        JOIN customers c ON c.id = v.customer_id
        ORDER BY c.name
    """).fetchall()
    conn.close()
    return render_template("all.html", rows=rows)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)