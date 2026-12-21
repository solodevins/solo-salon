"""Private Telegram booking flow. All times are local to Samara."""
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone

from database import DATABASE
from docs.dialog import BOOK, HOME, MAIN, PRICES, WEBSITE, card, reply

ZONE = timezone(timedelta(hours=4))
DAYS = ("пн", "вт", "ср", "чт", "пт", "сб", "вс")
MINE = "Мои заявки"
STATUS = {"pending": "Ожидает подтверждения", "confirmed": "Подтверждена",
          "cancelled": "Отменена", "declined": "Отклонена"}
DETAILS = """
    SELECT a.*, c.name AS client, c.username, h.name AS haircut, m.name AS master
    FROM appointments a JOIN clients c ON c.telegram_id=a.client_id
    JOIN haircuts h ON h.id=a.haircut_id JOIN masters m ON m.id=a.master_id
"""


def remember(db, user, now):
    name = " ".join(user.get(k) or "" for k in ("first_name", "last_name")).strip()
    stamp = now.isoformat(timespec="seconds")
    db.execute("""
        INSERT INTO clients(telegram_id,name,username,created_at,last_seen)
        VALUES (?,?,?,?,?) ON CONFLICT(telegram_id) DO UPDATE SET
          name=excluded.name, username=excluded.username, last_seen=excluded.last_seen
    """, (user["id"], name, user.get("username"), stamp, stamp))
    return name


def summary(row):
    visit = datetime.fromisoformat(row["visit"]).strftime("%d.%m.%Y в %H:%M")
    return (f"№{row['id']} · {STATUS[row['status']]}\n{visit} · {row['master']}\n"
            f"{row['haircut']} · {row['price']} ₽")


def history(db, uid, page=0):
    rows = db.execute(DETAILS + """
        WHERE a.client_id=? ORDER BY a.id DESC LIMIT 5 OFFSET ?
    """, (uid, page * 4)).fetchall()
    actions = [[(f"Отменить №{r['id']}", f"cancel:{r['id']}")] for r in rows[:4]
               if r["status"] in ("pending", "confirmed")]
    if page:
        actions.append([("‹ Новее", f"list:{page-1}")])
    if len(rows) > 4:
        actions.append([("Ранее ›", f"list:{page+1}")])
    body = "\n\n".join(summary(r) for r in rows[:4]) or "Заявок пока нет."
    return card(MINE, body, actions + [[BOOK, HOME]])


def available(db, uid, master, days, now):
    busy = {r[0] for r in db.execute("""
        SELECT visit FROM appointments WHERE (master_id=? OR client_id=?)
        AND visit>=? AND status IN ('pending','confirmed')
    """, (master, uid, now.strftime("%Y-%m-%d")))}
    slots = {}
    for offset in range(14):
        date = now.date() + timedelta(days=offset)
        if DAYS[date.weekday()] not in days.split(", "):
            continue
        for hour in range(10, 19):
            visit = datetime(date.year, date.month, date.day, hour, tzinfo=ZONE)
            if visit > now and visit.strftime("%Y-%m-%d %H:%M") not in busy:
                slots.setdefault(date.strftime("%Y%m%d"), []).append(hour)
    return slots


def choose(db, uid, name, now, action):
    parts = action.split(":")
    if len(parts) < 3 or not all(p.isascii() and p.isdigit() for p in parts[1:3]):
        return reply(HOME)
    cut_id, master_id = map(int, parts[1:3])
    cut = db.execute("SELECT * FROM haircuts WHERE id=?", (cut_id,)).fetchone()
    master = db.execute("SELECT * FROM masters WHERE id=?", (master_id,)).fetchone()
    if not cut and not master:
        halls = db.execute("SELECT * FROM halls ORDER BY id")
        return card("Заявка на стрижку", "Выберите зал. Заявка сохраняется в SOLO. "
                    "Для прямой записи в «Чио Чио» используйте сайт сети.",
                    [[(h["name"], "Стрижки · " + h["name"])] for h in halls]
                    + [[WEBSITE], [PRICES], [MINE, HOME]])
    if not cut:
        cuts = db.execute("SELECT * FROM haircuts WHERE hall_id=? ORDER BY id", (master["hall_id"],))
        return card("Выберите стрижку", master["name"],
                    [[(f"{c['name']} · {c['price']} ₽", f"book:{c['id']}:{master_id}")]
                     for c in cuts] + [[HOME]])
    if not master or master["hall_id"] != cut["hall_id"]:
        people = db.execute("SELECT * FROM masters WHERE hall_id=? ORDER BY id", (cut["hall_id"],))
        return card("Выберите мастера", cut["name"],
                    [[(m["name"] + " · " + m["days"], f"book:{cut_id}:{m['id']}")]
                     for m in people] + [[HOME]], cut["photo"])
    title = f"{cut['name']} · {cut['price']} ₽ · {master['name']}"
    prefix = f"book:{cut_id}:{master_id}"
    slots = available(db, uid, master_id, master["days"], now)
    day = parts[3] if len(parts) > 3 else ""
    if day not in slots:
        rows = []
        for value in slots:
            date = datetime.strptime(value, "%Y%m%d")
            rows.append([(DAYS[date.weekday()] + date.strftime(" · %d.%m"), prefix + ":" + value)])
        hint = "Выберите дату" if rows else "Нет свободного времени на ближайшие 14 дней"
        if day:
            hint = "Это время уже недоступно. Выберите другую дату"
        return card(hint, title, rows + [[("‹ Мастера", f"book:{cut_id}:0"), HOME]])
    prefix += ":" + day
    hour = int(parts[4]) if len(parts) > 4 and parts[4].isdigit() else -1
    if hour not in slots[day]:
        times = [(f"{h}:00", prefix + ":" + str(h)) for h in slots[day]]
        rows = [times[i:i+3] for i in range(0, len(times), 3)]
        return card("Время по Самаре", title + "\n" + day[6:] + "." + day[4:6],
                    rows + [[("‹ Даты", f"book:{cut_id}:{master_id}"), HOME]])
    visit = datetime.strptime(day, "%Y%m%d").replace(hour=hour)
    price = cut["price"]
    if parts[0] == "save" and len(parts) == 7 and parts[5] == str(price):
        key = str(uid) + ":" + parts[6]
        db.execute("""
            INSERT INTO appointments(client_id,haircut_id,master_id,visit,price,created_at,request_key)
            VALUES(?,?,?,?,?,?,?) ON CONFLICT(request_key) DO NOTHING
        """, (uid, cut_id, master_id, visit.strftime("%Y-%m-%d %H:%M"), price,
              now.isoformat(timespec="seconds"), key))
        row = db.execute(DETAILS + " WHERE a.request_key=?", (key,)).fetchone()
        return card("Заявка в SOLO", summary(row), [[MINE], [HOME]])
    confirm = f"save:{cut_id}:{master_id}:{day}:{hour}:{price}:{secrets.token_hex(5)}"
    body = (f"{name}\n{title}\n{visit:%d.%m.%Y в %H:%M} · Самара\n\n"
            "Заявка поступит администратору SOLO. Запись в сети «Чио Чио» оформляется отдельно.")
    return card("Проверьте заявку", body, [[("Подтвердить заявку", confirm)],
                [("Изменить время", prefix), ("Отмена", HOME)]], cut["photo"])


def process(user, text, callback=False):
    now = datetime.now(ZONE)
    uid = user["id"]
    with closing(sqlite3.connect(DATABASE, timeout=10)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        name = remember(db, user, now)
        q = text.strip().lower()
        if callback and q.startswith(("list:", "cancel:", "drop:")):
            command, _, value = q.partition(":")
            if not value.isascii() or not value.isdigit() or len(value) > 15:
                return history(db, uid)
            if command == "list":
                return history(db, uid, int(value))
            if command == "cancel":
                return card("Отменить заявку №" + value + "?", "Подтвердите отмену.",
                            [[("Да, отменить", "drop:" + value)], [MINE]])
            db.execute("""UPDATE appointments SET status='cancelled'
                          WHERE id=? AND client_id=? AND status IN ('pending','confirmed')""",
                       (int(value), uid))
            return history(db, uid)
        if q in (MINE.lower(), "/mine"):
            return history(db, uid)
        if q in (BOOK.lower(), "/book", "записаться"):
            return choose(db, uid, name, now, "book:0:0")
        if callback and q.startswith(("book:", "save:")):
            if q.startswith("save:"):
                key = str(uid) + ":" + q.split(":")[-1]
                row = db.execute(DETAILS + " WHERE a.request_key=?", (key,)).fetchone()
                if row:
                    return card("Заявка в SOLO", summary(row), [[MINE], [HOME]])
            return choose(db, uid, name, now, q)
        view = reply(text)
        if view["rows"] == MAIN:
            view["rows"] = MAIN[:-1] + [[BOOK, MINE]]
            view["body"] += "\nSOLO сохраняет ID, имя, ник и время обращения для работы с заявками."
        for table in ("haircuts", "masters"):
            for item in db.execute("SELECT id,name FROM " + table):
                if item["name"].lower() == q:
                    ids = f"{item['id']}:0" if table == "haircuts" else f"0:{item['id']}"
                    view["rows"] = [[("Оставить заявку", "book:" + ids) if b == BOOK else b
                                     for b in row] for row in view["rows"]]
                    return view
        return view
