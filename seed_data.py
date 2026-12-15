import sqlite3
from datetime import date, timedelta

conn = sqlite3.connect("reminders.db")
c = conn.cursor()

c.execute("DELETE FROM reminders")
c.execute("DELETE FROM vehicles")
c.execute("DELETE FROM customers")

today = date.today()

demo = [
    ("Sipho Nkosi",       "27820000001", "Tasbet Park",  "Range Rover", "Sport",       2016, 400, 120000, 12),
    ("Thandi Mokoena",    "27820000002", "Reyno Ridge",  "Land Rover",  "Discovery 4", 2014, 370, 145000, 12),
    ("Riaan van Wyk",     "27820000003", "Del Judor",    "Jaguar",      "XF",          2018, 380,  80000, 12),
    ("Lerato Dlamini",    "27820000004", "Tasbet Park",  "Land Rover",  "Defender",    2020,  60,  55000, 12),
    ("Ahmed Patel",       "27820000005", "Bankenveld",   "Range Rover", "Evoque",      2017, 200,  99000, 12),
    ("Zanele Khumalo",    "27820000006", "Reyno Ridge",  "Jaguar",      "F-Pace",      2019, 390,  62000, 12),
]

for name, phone, suburb, brand, model, year, offset, km, interval in demo:
    last_service = (today - timedelta(days=offset)).isoformat()
    c.execute("INSERT INTO customers (name, phone, suburb) VALUES (?, ?, ?)",
              (name, phone, suburb))
    cid = c.lastrowid
    c.execute("""INSERT INTO vehicles
        (customer_id, brand, model, year, last_service_date, last_service_km,
         interval_months, interval_km)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (cid, brand, model, year, last_service, km, interval, 10000))

conn.commit()
conn.close()
print(f"Seeded {len(demo)} demo customers.")