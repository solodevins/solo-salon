"""Общие правила для Telegram и браузера."""

SITE = "https://samara.chio-chio.ru/"
SERVICES = SITE + "services"
ADDRESS = "Самара, ул. Георгия Димитрова, 1А"
MAP = "https://yandex.ru/maps/51/samara/?text=Самара%20Георгия%20Димитрова%201А"
HALLS = ("Мужской зал", "Женский зал")
CUTS = [
    ("Под машинку", 650, "короткие", "Ровная длина по всей голове, открытые виски."),
    ("Кроп", 750, "короткие", "Текстурный верх с короткой прямой чёлкой."),
    ("Классика", 800, "средние", "Боковой пробор и плавный переход к вискам."),
    ("Андеркат", 950, "средние", "Удлинённый верх с зачёсом назад и короткие виски."),
    ("Гранж", 1100, "длинные", "Свободные пряди до плеч с мягкой градуировкой."),
    ("Пикси", 850, "короткие", "Короткий затылок и объёмная косая чёлка."),
    ("Боб", 900, "короткие", "Округлый силуэт с объёмом на затылке."),
    ("Каре", 950, "средние", "Чёткая линия среза до плеч без градуировки."),
    ("Каскад", 1150, "длинные", "Слои разной длины придают объём у лица."),
    ("Ровный срез", 700, "длинные", "Выравнивание концов с сохранением основной длины."),
]
STAFF = {
    "Илья": (0, "Короткие стрижки", "6 лет", "Школа барберов", "пн, ср, пт"),
    "Олег": (0, "Классика и длинные волосы", "8 лет", "Колледж сервиса", "вт, чт, сб, вс"),
    "Мария": (1, "Боб и пикси", "5 лет", "Академия красоты", "вт, чт, сб"),
    "Анна": (1, "Каре и каскад", "9 лет", "Колледж сервиса", "пн, ср, пт, вс"),
}
HOME = "Меню"
BOOK = "Запись"
FIND = "Подбор"
ROUTE = "Как добраться?"
MAIN = [list(HALLS), [FIND], ["О салоне", ROUTE], [BOOK]]
COMMANDS = {"/find": FIND, "/map": ROUTE, "/book": BOOK, "/masters": "Мастера"}
WEBSITE = ("Сайт «Чио Чио» ↗", SITE)
PRICES = ("Услуги и цены ↗", SERVICES)


def select(query):
    hall = next((i for i, h in enumerate(HALLS) if h[:3].lower() in query), None)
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
    return [i for i, (_, price, size, _) in enumerate(CUTS)
            if (hall is None or i // 5 == hall)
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
        return card("Мастера", "Выберите зал", [[(h, "Мастера · " + h) for h in HALLS], [HOME]])
    for i, hall in enumerate(HALLS):
        people = "Мастера · " + hall
        if query == hall.lower():
            return card(hall, "5 стрижек  ·  2 мастера",
                        [["Стрижки · " + hall], [people], [HOME]], i * 5 + 1)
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
    for i, (name, price, _, info) in enumerate(CUTS):
        if query == name.lower():
            hall = HALLS[i // 5]
            start = i // 5 * 5
            prev = CUTS[start + (i - 1) % 5][0]
            nxt = CUTS[start + (i + 1) % 5][0]
            return card(f"{name}  ·  {price} ₽", f"{hall}  ·  {i % 5 + 1} из 5\n\n{info}",
                        [[("‹ " + prev, prev), (nxt + " ›", nxt)],
                         [("Все стрижки", "Стрижки · " + hall), ("Мастера", "Мастера · " + hall)],
                         [HOME, BOOK]], i)
    matches = select(query)
    if matches is None:
        return card("Уточните запрос", "Введите название стрижки или выберите раздел.", MAIN)
    if not matches:
        return card("Совпадений нет", "Попробуйте изменить длину или бюджет.", [[FIND, HOME]])
    rows = [[(f"{CUTS[i][0]}  ·  {CUTS[i][1]} ₽", CUTS[i][0])] for i in matches]
    return card("Стрижки  ·  " + str(len(matches)), "Выберите стрижку для просмотра фото.",
                rows + [[FIND, HOME]], matches[0])


def buttons(row):
    return [(b, b) if isinstance(b, str) else b for b in row]

