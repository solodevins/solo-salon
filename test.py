"""Offline checks and benchmark for SOLO."""
from statistics import median
from time import perf_counter
from unittest.mock import patch

from bot import handle, keyboard, send
from docs.dialog import CUTS, STAFF, SITE, SERVICES, HALLS, reply, select

CASES = {
    "до 649": [],
    "до 650": [0],
    "мужские до 800": [0, 1, 2],
    "женские короткие до 900": [5, 6],
    "женские длинные": [8, 9],
    "средние": [2, 3, 7],
    "короткие до 900": [0, 1, 5, 6],
    "длинные до 700": [9],
    "мужские длинные до 1000": [],
    "женские до 950": [5, 6, 7, 9],
}


def check():
    calls = []

    def mock(method, **params):
        calls.append((method, params))

    for query, expected in CASES.items():
        assert select(query) == expected
        rows = keyboard(reply(query)["rows"])["inline_keyboard"]
        assert [row[0]["callback_data"] for row in rows[:-1]] == [CUTS[i][0] for i in expected]
    for i, (name, price, _, _) in enumerate(CUTS):
        send(1, name, call=mock)
        method, data = calls[-1]
        assert method == "sendPhoto" and data["photo"].startswith(b"\xff\xd8")
        assert str(price) in data["caption"] and reply(name)["photo"] == i
    for name, (hall, skill, years, school, days) in STAFF.items():
        profile = reply(name)
        assert HALLS[hall] in profile["title"]
        assert all(value in profile["body"] for value in (skill, years, school, days))
    for title in ("О салоне", "Запись", "/book"):
        rows = keyboard(reply(title)["rows"])["inline_keyboard"]
        assert [b["url"] for row in rows for b in row if "url" in b] == [SITE, SERVICES]
    message = {"chat": {"type": "private", "id": 1}, "message_id": 3}
    handle({"callback_query": {"id": "test", "message": message, "data": "Каре"}}, mock)
    assert [m for m, _ in calls[-2:]] == ["answerCallbackQuery", "editMessageMedia"]
    assert calls[-1][1]["image"].startswith(b"\xff\xd8")
    with patch("pathlib.Path.read_bytes", side_effect=FileNotFoundError):
        send(1, "Каре", call=mock)
    assert calls[-1][0] == "sendMessage" and "950" in calls[-1][1]["text"]
    pending = ["/start", "/masters", "/map", "/find", "/book", "???", "до 649"]
    visited = set()
    while pending:
        command = pending.pop()
        if command in visited:
            continue
        visited.add(command)
        for row in keyboard(reply(command)["rows"])["inline_keyboard"]:
            for item in row:
                if "callback_data" in item:
                    action = item["callback_data"]
                    assert len(action.encode()) <= 64
                    pending.append(action)
    print("OK", len(visited), "states")


def benchmark():
    samples = []
    queries = list(CASES) * 100
    for n in range(31):
        start = perf_counter()
        for query in queries:
            reply(query)
        elapsed = (perf_counter() - start) * 1000
        if n:
            samples.append(elapsed)
    samples.sort()
    print("min, median, p95, max (ms)")
    print(samples[0], median(samples), samples[28], samples[-1])


if __name__ == "__main__":
    check()
    benchmark()
