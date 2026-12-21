"""Local console for the salon administrator."""
import sqlite3
from contextlib import closing

from booking import DETAILS, summary
from database import DATABASE, initialize


def display(db, clients):
    if clients:
        for row in db.execute("SELECT * FROM clients ORDER BY last_seen DESC"):
            nick = "@" + row["username"] if row["username"] else "без ника"
            print(row["telegram_id"], row["name"], nick, row["last_seen"][:16])
        return
    for row in db.execute(DETAILS + " ORDER BY a.id DESC"):
        nick = "@" + row["username"] if row["username"] else "без ника"
        print(summary(row))
        print(row["client"], nick, "· Telegram ID", row["client_id"], "\n")


def main():
    initialize()
    with closing(sqlite3.connect(DATABASE)) as db:
        db.row_factory = sqlite3.Row
        show_clients = False
        while True:
            print("\nSOLO  ·  Время по Самаре")
            print("Клиенты:", db.execute("SELECT COUNT(*) FROM clients").fetchone()[0])
            print("Заявки:", db.execute("SELECT COUNT(*) FROM appointments").fetchone()[0])
            display(db, show_clients)
            print("\n1 — заявки   2 — клиенты   3 — подтвердить   4 — отклонить   0 — выход")
            choice = input("Выберите действие: ").strip()
            if choice == "0":
                return
            show_clients = choice == "2"
            if choice not in ("3", "4"):
                continue
            number = input("Номер заявки: ").strip()
            status = "confirmed" if choice == "3" else "declined"
            with db:
                changed = db.execute("""
                    UPDATE appointments SET status=? WHERE id=? AND status='pending'
                """, (status, number))
            print("Статус изменён." if changed.rowcount else "Нет такой ожидающей заявки.")


if __name__ == "__main__":
    main()
