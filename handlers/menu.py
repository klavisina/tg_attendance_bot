# Обработка главного меню

from telegram import Update
from telegram.ext import ContextTypes

from models.storage import Storage
from keyboards.keyboards import get_menu, schedule_menu, attendance_menu, group_attendance_day_menu
from states import MAIN_MENU, SCHEDULE_MENU, ATTENDANCE_MENU, GROUP_ATTENDANCE_DAY_SELECT
from utils.helpers import go

storage = Storage()


async def handle_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обработка действий главного меню
    """

    text = update.message.text
    user_id = str(update.effective_user.id)
    user = storage.get_user(user_id)

    if not user:
        await update.message.reply_text("Введи /start")
        return MAIN_MENU

    room = storage.get_room(user.get("room_id"))

    if text == "📅 Расписание":
        await update.message.reply_text(
            "Выбери период:",
            reply_markup=schedule_menu()
        )
        return go(SCHEDULE_MENU, user_id)

    elif text == "📊 Мои посещения":
        await update.message.reply_text(
            "Что хочешь сделать?",
            reply_markup=attendance_menu()
        )
        return go(ATTENDANCE_MENU, user_id)

    elif text == "👥 Посещения группы":
        await update.message.reply_text(
            "Выбери день:",
            reply_markup=group_attendance_day_menu()
        )
        return go(GROUP_ATTENDANCE_DAY_SELECT, user_id)

    elif text == "👤 Профиль":
        group = room["group"] if room else "не назначена"
        role = "Староста" if user["role"] == "elder" else "Студент"
        await update.message.reply_text(
            f"Имя: {user['name']}\n"
            f"Группа: {group}\n"
            f"Комната: {user['room_id']}\n"
            f"Роль: {role}"
        )

    return go(MAIN_MENU, user_id)