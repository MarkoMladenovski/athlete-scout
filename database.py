import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "athletes.db")

SPORTS = [
    "Football", "Basketball", "Soccer", "Baseball", "Tennis",
    "Track & Field", "Swimming", "Boxing", "MMA", "Golf",
    "Rugby", "Hockey", "Volleyball", "Other"
]

STATUSES = ["Watching", "Strong Prospect", "Hot Prospect", "Next Big Thing", "Signed"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS athletes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            sport       TEXT    NOT NULL,
            position    TEXT    DEFAULT '',
            age         INTEGER DEFAULT 0,
            nationality TEXT    DEFAULT '',
            score       REAL    DEFAULT 0,
            impact      REAL    DEFAULT 0,
            potential   REAL    DEFAULT 0,
            status      TEXT    DEFAULT 'Watching',
            recommendation TEXT DEFAULT '',
            notes       TEXT    DEFAULT '',
            date_added  TEXT    DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def add_athlete(data: dict) -> int:
    conn = get_connection()
    cur = conn.execute("""
        INSERT INTO athletes
            (name, sport, position, age, nationality, score, impact, potential, status, recommendation, notes)
        VALUES
            (:name, :sport, :position, :age, :nationality, :score, :impact, :potential, :status, :recommendation, :notes)
    """, data)
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_athlete(athlete_id: int, data: dict):
    conn = get_connection()
    conn.execute("""
        UPDATE athletes SET
            name=:name, sport=:sport, position=:position, age=:age,
            nationality=:nationality, score=:score, impact=:impact,
            potential=:potential, status=:status,
            recommendation=:recommendation, notes=:notes
        WHERE id=:id
    """, {**data, "id": athlete_id})
    conn.commit()
    conn.close()


def delete_athlete(athlete_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM athletes WHERE id=?", (athlete_id,))
    conn.commit()
    conn.close()


def get_all_athletes(search: str = "", sport: str = "", status: str = "") -> list:
    conn = get_connection()
    query = "SELECT * FROM athletes WHERE 1=1"
    params = []
    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")
    if sport and sport != "All":
        query += " AND sport=?"
        params.append(sport)
    if status and status != "All":
        query += " AND status=?"
        params.append(status)
    query += " ORDER BY score DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_athlete(athlete_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM athletes WHERE id=?", (athlete_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_stats() -> dict:
    conn = get_connection()
    total      = conn.execute("SELECT COUNT(*) FROM athletes").fetchone()[0]
    next_big   = conn.execute("SELECT COUNT(*) FROM athletes WHERE status='Next Big Thing'").fetchone()[0]
    avg_score  = conn.execute("SELECT AVG(score) FROM athletes").fetchone()[0] or 0
    top_sport  = conn.execute(
        "SELECT sport, COUNT(*) c FROM athletes GROUP BY sport ORDER BY c DESC LIMIT 1"
    ).fetchone()
    recent     = conn.execute(
        "SELECT * FROM athletes ORDER BY date_added DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return {
        "total":          total,
        "next_big_thing": next_big,
        "avg_score":      round(avg_score, 1),
        "top_sport":      top_sport["sport"] if top_sport else "—",
        "recent":         [dict(r) for r in recent],
    }
