CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    suburb TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER,
    vin_last6 TEXT,
    last_service_date TEXT,
    last_service_km INTEGER,
    interval_months INTEGER DEFAULT 12,
    interval_km INTEGER DEFAULT 10000,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    sent_on TEXT DEFAULT CURRENT_TIMESTAMP,
    channel TEXT DEFAULT 'whatsapp',
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);