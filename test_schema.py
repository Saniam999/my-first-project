import sqlite3
from pathlib import Path
from datetime import datetime, timezone

sql = Path(__file__).resolve().parents[1].joinpath(
    "sql/schema.sql"
).read_text()

db = sqlite3.connect(":memory:")
db.executescript(sql)

now = datetime.now(timezone.utc).isoformat()

db.execute(
    "INSERT INTO categories(name,kind,created_at) VALUES(?,?,?)",
    ("شخصی", "task", now)
)

cat = db.execute(
    "SELECT id FROM categories"
).fetchone()[0]

db.execute(
    """INSERT INTO tasks
    (title,category_id,created_at,updated_at)
    VALUES(?,?,?,?)""",
    ("تماس", cat, now, now)
)

task = db.execute(
    "SELECT id FROM tasks"
).fetchone()[0]

db.execute(
    """INSERT INTO reminders
    (task_id,first_at,interval_minutes,
    max_repeats,next_at,created_at)
    VALUES(?,?,?,?,?,?)""",
    (task, now, 20, 3, now, now)
)

db.execute(
    "INSERT INTO daily_templates(title,created_at) VALUES(?,?)",
    ("آب خوردن", now)
)

template = db.execute(
    "SELECT id FROM daily_templates"
).fetchone()[0]

db.execute(
    """INSERT INTO daily_checks
    (template_id,local_date,is_done)
    VALUES(?,?,?)""",
    (template, "2026-12-29", 1)
)

assert db.execute(
    "SELECT COUNT(*) FROM tasks"
).fetchone()[0] == 1

assert db.execute(
    "SELECT interval_minutes,max_repeats FROM reminders"
).fetchone() == (20, 3)

assert db.execute(
    "SELECT is_done FROM daily_checks"
).fetchone()[0] == 1

try:
    db.execute(
        """INSERT INTO daily_checks
        (template_id,local_date) VALUES(?,?)""",
        (template, "2026-12-29")
    )
    raise AssertionError("Duplicate accepted")
except sqlite3.IntegrityError:
    pass

try:
    db.execute(
        """INSERT INTO tasks
        (title,created_at,updated_at) VALUES(?,?,?)""",
        ("   ", now, now)
    )
    raise AssertionError("Empty title accepted")
except sqlite3.IntegrityError:
    pass

print("SCHEMA: OK")
print("TASK INSERT: OK")
print("REMINDER REPEAT SETTINGS: OK")
print("DAILY CHECK: OK")
print("DUPLICATE DAILY CHECK BLOCK: OK")
print("EMPTY TITLE BLOCK: OK")
print("ALL SCHEMA TESTS PASSED")
