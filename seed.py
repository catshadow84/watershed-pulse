import sqlite3
from pathlib import Path
from cs50 import SQL
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "watershed.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()

    db = SQL(f"sqlite:///{DB_PATH}")

    existing_users = db.execute("SELECT id FROM users WHERE username = ?", "demo_observer")
    if existing_users:
        demo_user_id = existing_users[0]["id"]
    else:
        demo_user_id = db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            "demo_observer",
            generate_password_hash("demo-pass-change-me"),
        )

    sites = [
        ("Lake Qaraoun", 33.5750, 35.6950, "Sample data: satellite and community disagree"),
        ("Lake Erie", 42.1500, -81.2000, "Sample data: both high, agree"),
        ("Lake Tahoe", 39.0968, -120.0324, "Sample data: both low, agree"),
        ("Litani River", 33.4300, 35.6000, "Sample data: no satellite reading (narrow river)"),
        ("Kouris Reservoir", 34.7380, 32.9270, "Sample data: too few reports to judge"),
    ]

    for name, lat, lon, note in sites:
        db.execute(
            """
            INSERT OR IGNORE INTO sites (name, lat, lon, demo_note)
            VALUES (?, ?, ?, ?)
            """,
            name,
            lat,
            lon,
            note,
        )

    site_ids = {
        row["name"]: row["id"]
        for row in db.execute("SELECT id, name FROM sites")
    }

    if db.execute("SELECT COUNT(*) AS c FROM readings")[0]["c"] == 0:
        sample_readings = [
            ("Lake Qaraoun", "2026-07-15", 80),
            ("Lake Erie", "2026-07-15", 85),
            ("Lake Tahoe", "2026-07-15", 10),
            ("Kouris Reservoir", "2026-07-15", 30),
        ]
        for site_name, r_date, score in sample_readings:
            db.execute(
                """
                INSERT INTO readings (site_id, reading_date, score, source_label)
                VALUES (?, ?, ?, ?)
                """,
                site_ids[site_name],
                r_date,
                score,
                "Sample satellite fixture (not safety advice)",
            )

    if db.execute("SELECT COUNT(*) AS c FROM reports")[0]["c"] == 0:
        sample_reports = [
            ("Lake Qaraoun", "2026-07-14", 0, 0, 0, "Sample clear shore report"),
            ("Lake Qaraoun", "2026-07-16", 1, 0, 0, "Sample green tint near bank"),
            ("Lake Erie", "2026-07-12", 1, 1, 0, "Sample green + odor"),
            ("Lake Erie", "2026-07-18", 1, 1, 1, "Sample bloom + odor + fish"),
            ("Lake Tahoe", "2026-07-10", 0, 0, 0, "Sample clear water"),
            ("Lake Tahoe", "2026-07-20", 0, 0, 0, "Sample no odor or fish"),
            ("Litani River", "2026-07-05", 1, 0, 0, "Sample upstream color note"),
            ("Litani River", "2026-07-15", 1, 1, 0, "Sample color + smell note"),
            ("Kouris Reservoir", "2026-07-15", 0, 1, 0, "Sample single odor report"),
        ]
        for site_name, obs_date, green, smell, fish, notes in sample_reports:
            db.execute(
                """
                INSERT INTO reports (site_id, user_id, observed_date, green_water, bad_smell, dead_fish, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                site_ids[site_name],
                demo_user_id,
                obs_date,
                green,
                smell,
                fish,
                notes,
            )

    print(f"Initialized and seeded {DB_PATH}")


if __name__ == "__main__":
    main()
