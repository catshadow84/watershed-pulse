CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    demo_note TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    reading_date TEXT NOT NULL,
    score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    source_label TEXT NOT NULL DEFAULT 'Sample satellite fixture (not safety advice)'
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    observed_date TEXT NOT NULL,
    green_water INTEGER NOT NULL CHECK (green_water IN (0, 1)),
    bad_smell INTEGER NOT NULL CHECK (bad_smell IN (0, 1)),
    dead_fish INTEGER NOT NULL CHECK (dead_fish IN (0, 1)),
    notes TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_readings_site_date ON readings(site_id, reading_date DESC);
CREATE INDEX IF NOT EXISTS idx_reports_site_date ON reports(site_id, observed_date DESC);
