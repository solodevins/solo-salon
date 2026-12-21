"""SQLite catalogue and static export for GitHub Pages."""
import os
import sqlite3
import shutil
import tempfile
from contextlib import closing
from pathlib import Path
from pprint import pformat

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "salon.db"


def initialize():
    if not DATABASE.exists():
        with tempfile.TemporaryDirectory(dir=DATABASE.parent) as folder:
            temp = Path(folder) / "new.db"
            shutil.copyfile(ROOT / "catalog.db", temp)
            try:
                if os.name == "nt":
                    temp.rename(DATABASE)
                else:
                    DATABASE.hardlink_to(temp)
            except FileExistsError:
                pass
    with closing(sqlite3.connect(DATABASE)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS clients (
                telegram_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL, username TEXT,
                created_at TEXT NOT NULL, last_seen TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY,
                client_id INTEGER NOT NULL REFERENCES clients(telegram_id),
                haircut_id INTEGER NOT NULL REFERENCES haircuts(id),
                master_id INTEGER NOT NULL REFERENCES masters(id),
                visit TEXT NOT NULL, price INTEGER NOT NULL,
                created_at TEXT NOT NULL, request_key TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending','confirmed','cancelled','declined'))
            );
            CREATE UNIQUE INDEX IF NOT EXISTS master_slot
                ON appointments(master_id,visit) WHERE status IN ('pending','confirmed');
            CREATE UNIQUE INDEX IF NOT EXISTS client_slot
                ON appointments(client_id,visit) WHERE status IN ('pending','confirmed');
        """)


def load_catalog():
    if not DATABASE.exists():
        initialize()
    with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        halls = dict(db.execute("SELECT id, name FROM halls ORDER BY id"))
        cuts = db.execute("""
            SELECT name, price, length, description, hall_id, photo
            FROM haircuts ORDER BY id
        """).fetchall()
        staff = db.execute("""
            SELECT name, hall_id, specialty, experience, school, days
            FROM masters ORDER BY id
        """).fetchall()
    return halls, cuts, {row[0]: row[1:] for row in staff}


def browser_catalog():
    names = ("HALLS", "CUTS", "STAFF")
    return "".join(f"{key} = {pformat(value, sort_dicts=False)}\n"
                   for key, value in zip(names, load_catalog()))


if __name__ == "__main__":
    target = ROOT / "docs" / "catalog.py"
    temp = target.with_suffix(".tmp")
    temp.write_text(browser_catalog(), encoding="utf-8")
    temp.replace(target)
