# Работа с API расписания УрФУ

import requests
import datetime
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://urfu.ru/",
}


def get_group_id(group_number: int) -> int:
    """
    Получение id группы по её номеру
    """
    url = f"https://urfu.ru/api/v2/schedule/groups?search={group_number}"

    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()

        groups = r.json()

        for g in groups:
            if str(group_number) in g.get("title", ""):
                return g["id"]

    except Exception as e:
        print("[GetGroupId ERROR]", e)

    return -1


def format_schedule(lessons: list[dict]) -> str:
    """
    Форматирование расписания
    """

    if not lessons:
        return "Пар нет 🎉"

    result = []

    grouped = {}

    for lesson in lessons:

        key = (lesson["pair"], lesson["title"])

        grouped.setdefault(key, [])
        grouped[key].append(lesson)

    for (pair, title), items in grouped.items():

        block = f"{pair}) {title}"

        details = []

        for item in items:

            teacher = item.get("teacher")
            room = item.get("room")
            comment = item.get("comment")

            line_parts = []

            if teacher:
                line_parts.append(teacher)

            if room:
                line_parts.append(f"ауд. {room}")

            line = ", ".join(line_parts)

            if comment:
                if line:
                    line += f"\n{comment}"
                else:
                    line = comment

            if line:
                details.append(line)

        if details:
            block += "\n" + "\n".join(details)

        result.append(block)

    return "\n\n".join(result)


def get_schedule(group_id: int, date: datetime.date):
    """
    Получение расписания по id группы
    """

    url = (
        f"https://urfu.ru/api/v2/schedule/groups/{group_id}/schedule"
        f"?date_gte={date}&date_lte={date}"
    )

    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()

        data = r.json()

        lessons = []

        for ev in data.get("events", []):

            title = re.sub(
                r"\s*\((подгруппа|лекция|практика|лаб.*?).*?\)",
                "",
                ev.get("title", ""),
                flags=re.IGNORECASE,
            ).strip()

            lessons.append({
                "pair": ev.get("pairNumber"),
                "title": title,
                "teacher": ev.get("teacherName"),
                "room": ev.get("auditoryTitle"),
                "comment": ev.get("comment"),
                "time_start": ev.get("timeBegin"),
                "time_end": ev.get("timeEnd"),
            })

        return lessons

    except Exception as e:
        print("[API ERROR]", e)
        return []