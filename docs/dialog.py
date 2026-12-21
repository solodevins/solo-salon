"""Общие правила для Telegram и браузера."""

SITE = "https://samara.chio-chio.ru/"
SERVICES = SITE + "services"
ADDRESS = "Самара, ул. Георгия Димитрова, 1А"
MAP = "https://yandex.ru/maps/51/samara/?text=Самара%20Георгия%20Димитрова%201А"
if __name__ == "docs.dialog":
    from database import load_catalog
    HALLS, CUTS, STAFF = load_catalog()
else:
    from catalog import HALLS, CUTS, STAFF


HOME = "Меню"
BOOK = "Запись"
FIND = "Подбор"
ROUTE = "Как добраться?"
MAIN = [list(HALLS.values()), [FIND], ["О салоне", ROUTE], [BOOK]]
COMMANDS = {"/find": FIND, "/map": ROUTE, "/book": BOOK, "/masters": "Мастера"}
WEBSITE = ("Сайт «Чио Чио» ↗", SITE)
PRICES = ("Услуги и цены ↗", SERVICES)


def select(query):
    hall = next((i for i, h in HALLS.items() if h[:3].lower() in query), None)
    length = next((s for s in ("корот", "средн", "длинн") if s in query), None)
    digits = ""
    for char in query:
        if char in "0123456789":
            digits += char
        elif digits:
            break
    if hall is None and not length and not digits:
        return None
    limit = int(digits[:9]) if digits else None
    return [i for i, (_, price, size, _, group, _) in enumerate(CUTS)
            if (hall is None or group == hall)
            and (not length or size.startswith(length))
            and (limit is None or price <= limit)]


def card(title, body, rows, photo=10):
    return {"title": title, "body": body, "rows": rows, "photo": photo}


def reply(text):
    query = text.strip().lower().replace("ё", "е")
    query = COMMANDS.get(query, query).lower()
    if query in ("меню", "/start", "/menu", "/help", "привет"):
        return card("SOLO  ·  Самара", "Выберите зал или напишите пожелания. "
                    "Например, «женские короткие до 900».\n\n"
                    "Цены и профили мастеров демонстрационные.", MAIN)
    if query == "подбор":
        return card("✦ Подбор стрижки", "Укажите зал, длину и бюджет в рублях. "
                    "Любой параметр можно пропустить.",
                    [["Мужские до 800"], ["Женские длинные"], ["Короткие до 900"], [HOME]])
    if any(word in query for word in ("адрес", "добрат", "карт", "проезд")):
        return card("📍 Как добраться", ADDRESS, [[("Яндекс Карты ↗", MAP)], [BOOK, HOME]])
    if any(word in query for word in ("запис", "телефон", "контакт")):
        return card("Запись на стрижку", "Выберите филиал на сайте «Чио Чио» "
                    "и уточните свободное время.\n\nСправочная  8 800 600-65-16",
                    [[("Записаться на сайте «Чио Чио» ↗", SITE)], [PRICES], [ROUTE, HOME]])
    if "салон" in query or "сайт" in query:
        return card("Чио Чио  ·  Самара", "Мужские и женские стрижки.\n\n" + ADDRESS,
                    [[WEBSITE], [PRICES], [ROUTE, BOOK], [HOME]])
    if query == "мастера":
        return card("Мастера", "Выберите зал", [[(h, "Мастера · " + h) for h in HALLS.values()], [HOME]])
    for i, hall in HALLS.items():
        people = "Мастера · " + hall
        if query == hall.lower():
            styles = [c for c in CUTS if c[4] == i]
            count = sum(1 for person in STAFF.values() if person[0] == i)
            return card(hall, f"Стрижки: {len(styles)}  ·  Мастера: {count}",
                        [["Стрижки · " + hall], [people], [HOME]], styles[0][5] if styles else 10)
        if query == people.lower():
            names = [name for name, info in STAFF.items() if info[0] == i]
            summary = [name + "  ·  " + STAFF[name][1] + "\n" + STAFF[name][4]
                       + "  ·  10:00–19:00" for name in names]
            return card(people, "\n\n".join(summary), [names, [hall, HOME]])
    for name, (i, skill, years, school, days) in STAFF.items():
        if query == name.lower():
            return card(name + "  ·  " + HALLS[i],
                        f"{skill}\nСтаж — {years}\nОбучение — {school}\n\n{days}  ·  10:00–19:00",
                        [[BOOK], ["Мастера · " + HALLS[i]], [HOME]])
    for name, price, _, info, group, photo in CUTS:
        if query == name.lower():
            hall = HALLS[group]
            names = [c[0] for c in CUTS if c[4] == group]
            pos = names.index(name)
            prev = names[pos - 1]
            nxt = names[(pos + 1) % len(names)]
            return card(f"{name}  ·  {price} ₽", f"{hall}  ·  {pos + 1} из {len(names)}\n\n{info}",
                        [[("‹ " + prev, prev), (nxt + " ›", nxt)],
                         [("Все стрижки", "Стрижки · " + hall), ("Мастера", "Мастера · " + hall)],
                         [HOME, BOOK]], photo)
    matches = select(query)
    if matches is None:
        return card("Уточните запрос", "Введите название стрижки или выберите раздел.", MAIN)
    if not matches:
        return card("Совпадений нет", "Попробуйте изменить длину или бюджет.", [[FIND, HOME]])
    rows = [[(f"{CUTS[i][0]}  ·  {CUTS[i][1]} ₽", CUTS[i][0])] for i in matches]
    return card("Стрижки  ·  " + str(len(matches)), "Выберите стрижку для просмотра фото.",
                rows + [[FIND, HOME]], CUTS[matches[0]][5])


def buttons(row):
    return [(b, b) if isinstance(b, str) else b for b in row]

