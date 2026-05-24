# Отметка посещаемости и просмотр посещений

import datetime

from telegram import Update
from telegram.ext import ContextTypes

from models.storage import Storage

from keyboards.keyboards import (
    get_menu,
    attendance_menu,
    attendance_day_menu,
    attendance_mark_menu,
    group_attendance_day_menu
)

from schedule_api import (
    get_group_id,
    get_schedule,
    format_schedule
)

from states import (
    MAIN_MENU,
    ATTENDANCE_MENU,
    ATTENDANCE_DAY_SELECT,
    MARKING_ATTENDANCE,
    ENTER_DATE,
    GROUP_ATTENDANCE_DAY_SELECT
)

from utils.helpers import go


storage = Storage()


# Статусы посещаемости
STATUS_LABELS = {
    "present": "Присутствовал",
    "absent": "Отсутствовал",
    "sick": "Болел"
}



def group_lessons_by_pair(lessons: list) -> list:
    """
    Группировка занятий по номеру пары
    (объединяет подгруппы одной пары)
    """

    grouped = {}

    for lesson in lessons:
        grouped.setdefault(lesson["pair"], [])
        grouped[lesson["pair"]].append(lesson)

    return list(grouped.values())


def format_attendance_block(group: list, status_map: dict, date: str) -> str:
    """
    Форматирование блока посещаемости одной пары
    """

    text = format_schedule(group)

    for lesson in group:

        status_raw = status_map.get(str(lesson["pair"]))
        status_text = STATUS_LABELS.get(status_raw, "-")

        text += f"\n📌 {status_text}"

    return text



async def handle_attendance_menu(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Обработка меню посещаемости
    """

    text = update.message.text
    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)


    if text == "⬅ Назад":

        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)


    if text == "Отметить посещения":

        await update.message.reply_text(
            "Выбери день:",
            reply_markup=attendance_day_menu()
        )

        return go(ATTENDANCE_DAY_SELECT, user_id)


    elif text == "Посмотреть мои посещения":

        await update.message.reply_text(
            "Выбери день:",
            reply_markup=attendance_day_menu()
        )

        context.user_data["attendance_view"] = True

        return go(ATTENDANCE_DAY_SELECT, user_id)


    await update.message.reply_text(
        "Выбери кнопку",
        reply_markup=attendance_menu()
    )

    return go(ATTENDANCE_MENU, user_id)


# Выбор дня
async def handle_attendance_day(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Выбор даты для посещаемости
    """

    text = update.message.text
    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)
    room = storage.get_room(user["room_id"])


    if text == "⬅ Назад":

        await update.message.reply_text(
            "Что хочешь сделать?",
            reply_markup=attendance_menu()
        )

        return go(ATTENDANCE_MENU, user_id)

    today = datetime.date.today()


    if text == "Сегодня":
        target = today


    elif text == "Вчера":
        target = today - datetime.timedelta(days=1)


    elif text == "Определённая дата":

        context.user_data["date_mode"] = "attendance"

        await update.message.reply_text(
            "Введи дату (дд.мм.гггг):"
        )

        return go(ENTER_DATE, user_id)


    else:

        await update.message.reply_text(
            "Выбери кнопку",
            reply_markup=attendance_day_menu()
        )

        return go(ATTENDANCE_DAY_SELECT, user_id)

    group_id = get_group_id(int(room["group"]))

    raw_lessons = sorted(
        get_schedule(group_id, target),
        key=lambda x: int(x["pair"])
    )


    if not raw_lessons:

        await update.message.reply_text(
            "Пар нет 🎉",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    grouped = group_lessons_by_pair(raw_lessons)
    day_key = target.strftime("%d.%m.%Y")

    # Просмотр посещаемости
    if context.user_data.get("attendance_view"):

        context.user_data["attendance_view"] = False

        attendance = storage.get_user_attendance(user_id)
        day_attendance = attendance.get(day_key)

        if not day_attendance:

            await update.message.reply_text(
                "ℹ️ Нет данных о посещаемости за этот день.\n"
                "Попробуй отметить посещения.",
                reply_markup=get_menu(user)
            )

            return go(MAIN_MENU, user_id)

        msg = f"📅 {day_key}\n\n"

        for group in grouped:

            msg += format_attendance_block(
                group,
                day_attendance,
                day_key
            ) + "\n\n"

        await update.message.reply_text(
            msg,
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    context.user_data["attendance_date"] = day_key
    context.user_data["lessons"] = grouped
    context.user_data["lesson_index"] = 0

    first = grouped[0]

    await update.message.reply_text(
        f"📅 {day_key}\n\n"
        f"{format_schedule(first)}\n\n"
        f"Выбери статус:",
        reply_markup=attendance_mark_menu()
    )

    return go(MARKING_ATTENDANCE, user_id)



async def handle_mark_attendance(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Обработка отметки посещаемости по парам
    """

    text = update.message.text
    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)


    if text == "⬅ Назад":

        await update.message.reply_text(
            "Что хочешь сделать?",
            reply_markup=attendance_menu()
        )

        return go(ATTENDANCE_MENU, user_id)

    statuses = {
        "Присутствовал": "present",
        "Отсутствовал": "absent",
        "Болел": "sick"
    }


    if text not in statuses:

        await update.message.reply_text(
            "Выбери кнопку",
            reply_markup=attendance_mark_menu()
        )

        return go(MARKING_ATTENDANCE, user_id)

    lessons = context.user_data["lessons"]
    lesson_index = context.user_data["lesson_index"]

    group = lessons[lesson_index]

    storage.save_attendance(
        user_id=user_id,
        date=context.user_data["attendance_date"],
        lesson_index=group[0]["pair"],
        status=statuses[text]
    )


    if text == "Болел":

        await update.message.reply_text(
            "🗂 Не забудь отдать справку старосте"
        )

    lesson_index += 1


    if lesson_index >= len(lessons):

        await update.message.reply_text(
            "Посещения сохранены ✅",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    context.user_data["lesson_index"] = lesson_index

    next_group = lessons[lesson_index]

    await update.message.reply_text(
        f"{format_schedule(next_group)}\n\n"
        f"Выбери статус:",
        reply_markup=attendance_mark_menu()
    )

    return go(MARKING_ATTENDANCE, user_id)



def build_group_attendance_table(
    students: list,
    pairs: list,
    attendance_data: dict,
    date: str
) -> str:
    """
    Таблица посещаемости группы за день
    """

    SYMBOL = {
        "present": "п",
        "absent": "н",
        "sick": "б",
    }

    sorted_students = sorted(students, key=lambda u: u.get("name", ""))

    max_name = max((len(u.get("name", "")) for u in sorted_students), default=10)
    name_col = max(max_name, 10)

    header = " " * (name_col + 2) + "  ".join(str(p) for p in pairs)
    lines = [f"Посещения группы за {date}:", "", header]

    for student in sorted_students:

        uid = str(student["id"])
        day_data = attendance_data.get(uid, {}).get(date, {})

        symbols = []

        for pair in pairs:
            status = day_data.get(str(pair))
            symbols.append(SYMBOL.get(status, "_"))

        name = student.get("name", "???")
        padded_name = name.ljust(name_col)

        row = f"{padded_name}  " + "  ".join(symbols)
        lines.append(row)

    lines += [
        "",
        "б - болел",
        "п - присутствовал",
        "н - отсутствовал",
        "_ - не отметился",
    ]

    return "\n".join(lines)



async def handle_group_attendance_day(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Выбор даты для просмотра посещаемости группы
    """

    text = update.message.text
    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)

    # ===== ВОЗВРАТ =====

    if text == "⬅ Назад":

        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    today = datetime.date.today()


    if text == "Сегодня":
        target = today

    elif text == "Вчера":
        target = today - datetime.timedelta(days=1)

    elif text == "Определённая дата":

        context.user_data["date_mode"] = "group_attendance"

        await update.message.reply_text(
            "Введи дату (дд.мм.гггг):"
        )

        return go(ENTER_DATE, user_id)

    else:

        await update.message.reply_text(
            "Выбери кнопку",
            reply_markup=group_attendance_day_menu()
        )

        return go(GROUP_ATTENDANCE_DAY_SELECT, user_id)

    return await _send_group_attendance(update, context, user, target)


async def _send_group_attendance(
    update,
    context,
    user,
    target: datetime.date
):
    """
    Отправка таблицы посещаемости
    """

    user_id = str(update.effective_user.id)

    room = storage.get_room(user["room_id"])
    group_id = get_group_id(int(room["group"]))
    date_str = target.strftime("%d.%m.%Y")

    raw_lessons = sorted(
        get_schedule(group_id, target),
        key=lambda x: int(x["pair"])
    )


    if not raw_lessons:

        await update.message.reply_text(
            "Пар нет 🎉",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    pairs = list(dict.fromkeys(l["pair"] for l in raw_lessons))

    students = storage.get_room_students(user["room_id"])
    attendance_data = storage.get_all_attendance()

    table = build_group_attendance_table(
        students,
        pairs,
        attendance_data,
        date_str
    )

    await update.message.reply_text(
        f"<pre>{table}</pre>",
        parse_mode="HTML",
        reply_markup=get_menu(user)
    )

    return go(MAIN_MENU, user_id)