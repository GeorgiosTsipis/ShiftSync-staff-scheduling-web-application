import sqlite3
from pathlib import Path
from models import Staff, Shift, Conflict, MIN_STAFF, DAYS, SHIFTS

DB_PATH = Path(__file__).parent / "shiftsync.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist and seed sample staff."""
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS staff (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                name      TEXT    NOT NULL,
                role      TEXT    NOT NULL,
                phone     TEXT    DEFAULT '',
                email     TEXT    DEFAULT '',
                is_active INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS shifts (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                staff_id   INTEGER NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
                day        TEXT    NOT NULL,
                shift_type TEXT    NOT NULL,
                week_start TEXT    NOT NULL,
                note       TEXT    DEFAULT '',
                UNIQUE(staff_id, day, week_start)
            );
        """)

        # Seed with sample staff if empty
        count = conn.execute("SELECT COUNT(*) FROM staff").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO staff (name, role, phone) VALUES (?, ?, ?)",
                [
                    ("Georgios Tsipis", "Manager",   "+30 698 000 0001"),
                    ("Maria Papadaki",  "Waiter",    "+30 698 000 0002"),
                    ("Nikos Alexiou",   "Chef",      "+30 698 000 0003"),
                    ("Elena Stavrou",   "Bartender", "+30 698 000 0004"),
                    ("Kostas Dimitriou","Waiter",    "+30 698 000 0005"),
                ]
            )


# ── Staff CRUD ───────────────────────────────────────────────────────────
def get_all_staff(active_only: bool = True) -> list[Staff]:
    with get_conn() as conn:
        query = "SELECT * FROM staff"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY name"
        rows = conn.execute(query).fetchall()
    return [Staff(**dict(r)) for r in rows]


def get_staff_by_id(staff_id: int) -> Staff | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM staff WHERE id = ?", (staff_id,)).fetchone()
    return Staff(**dict(row)) if row else None


def add_staff(name: str, role: str, phone: str = "", email: str = "") -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO staff (name, role, phone, email) VALUES (?, ?, ?, ?)",
            (name.strip(), role, phone.strip(), email.strip())
        )
        return cur.lastrowid


def update_staff(staff_id: int, name: str, role: str, phone: str, email: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE staff SET name=?, role=?, phone=?, email=? WHERE id=?",
            (name.strip(), role, phone.strip(), email.strip(), staff_id)
        )


def deactivate_staff(staff_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE staff SET is_active = 0 WHERE id = ?", (staff_id,))


# ── Shift CRUD ────────────────────────────────────────────────────────────
def get_shifts_for_week(week_start: str) -> list[Shift]:
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT sh.id, sh.staff_id, st.name AS staff_name, st.role AS staff_role,
                   sh.day, sh.shift_type, sh.week_start, sh.note
            FROM shifts sh
            JOIN staff st ON st.id = sh.staff_id
            WHERE sh.week_start = ?
            ORDER BY sh.day, sh.shift_type
        """, (week_start,)).fetchall()
    return [Shift(**dict(r)) for r in rows]


def assign_shift(staff_id: int, day: str, shift_type: str,
                 week_start: str, note: str = "") -> bool:
    """Returns False if already assigned (duplicate), True on success."""
    try:
        with get_conn() as conn:
            conn.execute(
                """INSERT INTO shifts (staff_id, day, shift_type, week_start, note)
                   VALUES (?, ?, ?, ?, ?)""",
                (staff_id, day, shift_type, week_start, note)
            )
        return True
    except sqlite3.IntegrityError:
        return False


def remove_shift(shift_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM shifts WHERE id = ?", (shift_id,))


def clear_week(week_start: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM shifts WHERE week_start = ?", (week_start,))


# ── Conflict detection ────────────────────────────────────────────────────
def detect_conflicts(week_start: str) -> list[Conflict]:
    shifts = get_shifts_for_week(week_start)
    conflicts = []

    for day in DAYS:
        for shift_type in SHIFTS:
            day_shifts = [s for s in shifts if s.day == day and s.shift_type == shift_type]

            # Double booking: same staff assigned twice on the same day
            seen_staff = {}
            for s in shifts:  # check across all shifts on that day
                if s.day == day:
                    if s.staff_id in seen_staff:
                        conflicts.append(Conflict(
                            type="double_booking",
                            message=f"{s.staff_name} is assigned to multiple shifts on {day}.",
                            day=day,
                            shift_type=shift_type,
                        ))
                    seen_staff[s.staff_id] = True

            # Understaffed: fewer than minimum required
            if 0 < len(day_shifts) < MIN_STAFF[shift_type]:
                conflicts.append(Conflict(
                    type="understaffed",
                    message=f"{day} {shift_type} is understaffed ({len(day_shifts)}/{MIN_STAFF[shift_type]} required).",
                    day=day,
                    shift_type=shift_type,
                ))

    # Deduplicate
    seen = set()
    unique = []
    for c in conflicts:
        key = (c.type, c.day, c.shift_type, c.message)
        if key not in seen:
            seen.add(key)
            unique.append(c)

    return unique