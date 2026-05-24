# Работа с расписанием

import datetime

from telegram import Update
from telegram.ext import ContextTypes

from models.storage import Storage
from keyboards.keyboards import get_menu, schedule_menu
from schedule_api import (
    get_group_id,
    get_schedule,
    format_schedule
)

from states import MAIN_MENU, SCHEDULE_MENU, ENTER_DATE
from utils.helpers import go, get_academic_year_bounds

storage = Storage()


async def handle_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Обработка меню расписания
    """

    text = update.message.text

    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)

    room = storage.get_room(user.get("room_id"))

    # Возврат в главное меню
    if text == "⬅ Назад":

        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    # Проверка существования комнаты
    if not room:

        await update.message.reply_text(
            "Комната не найдена"
        )

        return go(MAIN_MENU, user_id)

    # Получение id группы
    group_id = get_group_id(int(room["group"]))

    today = datetime.date.today()

    if text == "Сегодня":

        target = today

    elif text == "Завтра":

        target = today + datetime.timedelta(days=1)

    elif text == "Неделя":

        msg = ""

        for i in range(7):

            d = today + datetime.timedelta(days=i)

            lessons = sorted(
                get_schedule(group_id, d),
                key=lambda x: int(x["pair"])
            )

            if lessons:

                msg += (
                    f"\n📅 {d.strftime('%d.%m.%Y')}\n\n"
                    f"{format_schedule(lessons)}\n\n"
                )

        await update.message.reply_text(
            msg or "Нет пар",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    elif text == "Определённая дата":

        context.user_data["date_mode"] = "schedule"

        await update.message.reply_text(
            "Введи дату (дд.мм.гггг):"
        )

        return go(ENTER_DATE, user_id)

    else:

        await update.message.reply_text(
            "Выбери кнопку:",
            reply_markup=schedule_menu()
        )

        return go(SCHEDULE_MENU, user_id)

    lessons = sorted(
        get_schedule(group_id, target),
        key=lambda x: int(x["pair"])
    )

    msg = (
        f"📅 {target.strftime('%d.%m.%Y')}\n\n"
        f"{format_schedule(lessons)}"
    )

    await update.message.reply_text(
        msg,
        reply_markup=get_menu(user)
    )

    return go(MAIN_MENU, user_id)


async def handle_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Обработка введённой даты
    """

    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)

    room = storage.get_room(user["room_id"])

    try:

        target = datetime.datetime.strptime(
            update.message.text,
            "%d.%m.%Y"
        ).date()

    except ValueError:

        await update.message.reply_text(
            "Неверный формат даты. Введи дд.мм.гггг:"
        )

        return go(ENTER_DATE, user_id)

    today = datetime.date.today()

    start_year, end_year = get_academic_year_bounds(today)

    # Проверка даты на принадлежность учебному году
    if not (start_year <= target <= end_year):

        await update.message.reply_text(
            "Дата вне учебного года"
        )

        return go(ENTER_DATE, user_id)

    group_id = get_group_id(int(room["group"]))

    # Получение расписания
    lessons = sorted(
        get_schedule(group_id, target),
        key=lambda x: int(x["pair"])
    )

    mode = context.user_data.get("date_mode")

    # Просмотр расписания
    if mode == "schedule":

        msg = (
            f"📅 {target.strftime('%d.%m.%Y')}\n\n"
            f"{format_schedule(lessons)}"
        )

        await update.message.reply_text(
            msg,
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    # Отметка посещаемости
    elif mode == "attendance":

        if not lessons:

            await update.message.reply_text(
                "Пар нет 🎉",
                reply_markup=get_menu(user)
            )

            return go(MAIN_MENU, user_id)

        from keyboards.keyboards import attendance_mark_menu
        from handlers.attendance import group_lessons_by_pair

        # Группировка пар
        grouped = group_lessons_by_pair(lessons)

        context.user_data["attendance_date"] = (
            target.strftime("%d.%m.%Y")
        )

        context.user_data["lessons"] = grouped
        context.user_data["lesson_index"] = 0

        first = grouped[0]

        await update.message.reply_text(
            f"📅 {target.strftime('%d.%m.%Y')}\n\n"
            f"{format_schedule(first)}\n\n"
            f"Выбери статус:",
            reply_markup=attendance_mark_menu()
        )

        from states import MARKING_ATTENDANCE

        return go(MARKING_ATTENDANCE, user_id)

    # Просмотр посещаемости группы
    elif mode == "group_attendance":

        from handlers.attendance import _send_group_attendance

        user = storage.get_user(user_id)

        return await _send_group_attendance(
            update,
            context,
            user,
            target
        )

    await update.message.reply_text(
        "Ошибка режима"
    )

    return go(MAIN_MENU, user_id)