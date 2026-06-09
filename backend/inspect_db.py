import sqlite3
from pathlib import Path

db_path = Path("realestate_local.db")
if not db_path.exists():
    print("no db file")
else:
    c = sqlite3.connect(db_path)
    print("tables:", [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()])
    print("property_images cols:", c.execute("PRAGMA table_info(property_images)").fetchall())
    print("properties cols:", c.execute("PRAGMA table_info(properties)").fetchall())
