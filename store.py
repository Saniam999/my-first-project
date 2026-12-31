import sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "sql" / "schema.sql"
DB = ROOT / "assistant.db"

def now():
    return datetime.now(timezone.utc).isoformat()

class Store:
    def __init__(self, path=DB):
        self.path = str(path)
        with self.connect() as db:
            db.executescript(SCHEMA.read_text(encoding="utf-8"))

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def add_category(self, name, kind="task"):
        name = name.strip()
        if not name:
            raise ValueError("عنوان دسته خالی است")
        if kind not in ("task", "routine"):
            raise ValueError("نوع دسته نامعتبر است")

        with self.connect() as db:
            cur = db.execute(
                """INSERT INTO categories(name,kind,created_at)
                VALUES(?,?,?)""",
                (name, kind, now())
            )
            return cur.lastrowid

    def add_task(self, title, category_id=None, due_at=None,
                 recurrence="none", interval=1):
        from core import clean_title, validate_recurrence

        title = clean_title(title)
        recurrence, interval = validate_recurrence(
            recurrence, interval
        )

        if due_at is not None:
            from core import parse_iso_datetime
            due_at = parse_iso_datetime(due_at).isoformat()

        with self.connect() as db:
            cur = db.execute(
                """INSERT INTO tasks
                (title,category_id,due_at,recurrence,
                recurrence_interval,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?)""",
                (title, category_id, due_at, recurrence,
                 interval, now(), now())
            )
            return cur.lastrowid

    def list_tasks(self, status=None):
        with self.connect() as db:
            if status:
                rows = db.execute(
                    """SELECT * FROM tasks
                    WHERE status=? ORDER BY due_at,id""",
                    (status,)
                ).fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM tasks ORDER BY due_at,id"
                ).fetchall()
            return [dict(r) for r in rows]

    def complete_task(self, task_id):
        with self.connect() as db:
            cur = db.execute(
                """UPDATE tasks SET status='done',updated_at=?
                WHERE id=? AND status='open'""",
                (now(), task_id)
            )
            return cur.rowcount == 1

    def delete_task(self, task_id):
        with self.connect() as db:
            cur = db.execute(
                "DELETE FROM tasks WHERE id=?",
                (task_id,)
            )
            return cur.rowcount == 1

    def add_daily_template(self, title, category_id=None):
        from core import clean_title
        title = clean_title(title)

        with self.connect() as db:
            cur = db.execute(
                """INSERT INTO daily_templates
                (title,category_id,created_at)
                VALUES(?,?,?)""",
                (title, category_id, now())
            )
            return cur.lastrowid

    def set_daily_check(self, template_id, date, done=True):
        if not isinstance(done, bool):
            raise ValueError("وضعیت تیک نامعتبر است")

        with self.connect() as db:
            cur = db.execute(
                """INSERT INTO daily_checks
                (template_id,local_date,is_done,done_at)
                VALUES(?,?,?,?)
                ON CONFLICT(template_id,local_date)
                DO UPDATE SET
                is_done=excluded.is_done,
                done_at=excluded.done_at""",
                (template_id, date, int(done), now() if done else None)
            )
            return cur.rowcount

    def daily_status(self, date):
        with self.connect() as db:
            rows = db.execute(
                """SELECT t.id,t.title,
                COALESCE(c.is_done,0) AS is_done
                FROM daily_templates t
                LEFT JOIN daily_checks c
                ON c.template_id=t.id AND c.local_date=?
                WHERE t.is_active=1
                ORDER BY t.sort_order,t.id""",
                (date,)
            ).fetchall()
            return [dict(r) for r in rows]
