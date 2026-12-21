"""SQLite catalogue and static export for GitHub Pages."""
import sqlite3
from contextlib import closing
from pathlib import Path
from pprint import pformat

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "salon.db"


def load_catalog():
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
