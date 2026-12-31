import sys
import sqlite3
import json
import datetime

print("PYTHON:", sys.version)
print("SQLITE:", sqlite3.sqlite_version)

data = {"project": "MyAssistant", "status": "working"}
print("JSON:", json.dumps(data))

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
db.execute("INSERT INTO test (name) VALUES (?)", ("Test successful",))
result = db.execute("SELECT name FROM test").fetchone()
print("DATABASE:", result[0])

print("DATE:", datetime.date.today())
print("ALL TESTS PASSED")
