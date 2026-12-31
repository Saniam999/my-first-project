PRAGMA foreign_keys = ON;

CREATE TABLE categories (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('task','routine')),
 sort_order INTEGER NOT NULL DEFAULT 0,
 is_active INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL
);

CREATE TABLE tasks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 title TEXT NOT NULL CHECK(length(trim(title)) > 0),
 category_id INTEGER REFERENCES categories(id),
 due_at TEXT,
 status TEXT NOT NULL DEFAULT 'open'
 CHECK(status IN ('open','done','cancelled')),
 recurrence TEXT NOT NULL DEFAULT 'none'
 CHECK(recurrence IN ('none','daily','weekly','monthly','custom')),
 recurrence_interval INTEGER NOT NULL DEFAULT 1
 CHECK(recurrence_interval > 0),
 created_at TEXT NOT NULL,
 updated_at TEXT NOT NULL
);

CREATE TABLE daily_templates (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 title TEXT NOT NULL CHECK(length(trim(title)) > 0),
 category_id INTEGER REFERENCES categories(id),
 sort_order INTEGER NOT NULL DEFAULT 0,
 is_active INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL
);

CREATE TABLE daily_checks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 template_id INTEGER NOT NULL REFERENCES daily_templates(id),
 local_date TEXT NOT NULL,
 is_done INTEGER NOT NULL DEFAULT 0,
 done_at TEXT,
 UNIQUE(template_id, local_date)
);

CREATE TABLE reminders (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 task_id INTEGER NOT NULL REFERENCES tasks(id),
 first_at TEXT NOT NULL,
 interval_minutes INTEGER NOT NULL DEFAULT 0,
 max_repeats INTEGER NOT NULL DEFAULT 1,
 sent_count INTEGER NOT NULL DEFAULT 0,
 next_at TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'active'
 CHECK(status IN ('active','paused','finished','cancelled')),
 created_at TEXT NOT NULL
);

CREATE INDEX idx_tasks_status_due
ON tasks(status,due_at);

CREATE INDEX idx_reminders_due
ON reminders(status,next_at);

CREATE INDEX idx_daily_checks_date
ON daily_checks(local_date);
