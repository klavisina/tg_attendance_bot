# Регистрация пользователя

from telegram import Update
from telegram.ext import ContextTypes

from models.storage import Storage

from keyboards.keyboards import (
    action_keyboard,
    get_menu
)

from states import (
    ENTERING_NAME,
    CHOOSING_ACTION,
    ENTERING_GROUP,
    ENTERING_ROOM_CODE,
    MAIN_MENU
)

from utils.helpers import go


storage = Storage()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Стартовая команда
    Проверяет, зарегистрирован ли пользователь
    """

    user_id = str(update.effective_user.id)

    user = storage.get_user(user_id)

    # Зарегестрирован

    if user:

        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    # Новый пользователь

    await update.message.reply_text(
        "👋 Привет! Я бот для расписания и посещаемости.\n\n"
        "Чтобы начать, введи свои фамилию и имя:"
    )

    return go(ENTERING_NAME, user_id)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Команда /help
    """

    await update.message.reply_text(
        "Помощь по боту\n\n"
        "📅 Расписание - просмотр пар (день / неделя / дата)\n"
        "📊 Посещаемость - отметка и просмотр посещений\n"
        "👥 Посещения группы - для старосты\n\n"
        "Команды:\n"
        "/start - главное меню\n"
        "/help - помощь"
    )


async def enter_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обработка ввода имени пользователя
    """

    user_id = str(update.effective_user.id)

    context.user_data["name"] = update.message.text.strip()

    await update.message.reply_text(
        "Выбери действие:",
        reply_markup=action_keyboard()
    )

    return go(CHOOSING_ACTION, user_id)


async def choose_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Выбор роли
    """

    user_id = str(update.effective_user.id)
    text = update.message.text

    # Создание комнаты

    if text == "Создать комнату":

        if storage.user_owns_room(user_id):

            await update.message.reply_text(
                "Ты уже создал комнату",
                reply_markup=action_keyboard()
            )

            return go(CHOOSING_ACTION, user_id)

        context.user_data["role"] = "elder"

        await update.message.reply_text("Введи номер группы (6 цифр после МЕН-):")

        return go(ENTERING_GROUP, user_id)

    # Присоединение к комнате

    elif text == "Присоединиться к комнате":

        context.user_data["role"] = "student"

        await update.message.reply_text("Введи код комнаты:")

        return go(ENTERING_ROOM_CODE, user_id)


    await update.message.reply_text(
        "Выбери кнопку",
        reply_markup=action_keyboard()
    )

    return go(CHOOSING_ACTION, user_id)


async def enter_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Создание комнаты по номеру группы
    """

    user_id = str(update.effective_user.id)
    group = update.message.text.strip()

    # Генерация комнаты
    room_id = storage.generate_room_id()

    storage.create_room(
        room_id=room_id,
        group=group,
        owner_id=user_id
    )

    # Создание пользователя
    user = {
        "id": user_id,
        "name": context.user_data["name"],
        "room_id": room_id,
        "role": "elder"
    }

    storage.save_user(user)

    await update.message.reply_text(
        f"Комната создана\n\nКод: {room_id}",
        reply_markup=get_menu(user)
    )

    return go(MAIN_MENU, user_id)


async def enter_room_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Присоединение к комнате по коду
    """

    user_id = str(update.effective_user.id)
    room_id = update.message.text.strip().upper()

    room = storage.get_room(room_id)

    # Проверка комнаты

    if not room:

        await update.message.reply_text(
            "Комната не найдена. Попробуй ещё раз:"
        )

        return go(ENTERING_ROOM_CODE, user_id)

    # Создание пользователя

    user = {
        "id": user_id,
        "name": context.user_data["name"],
        "room_id": room_id,
        "role": "student"
    }

    storage.save_user(user)

    await update.message.reply_text(
        "Регистрация завершена!",
        reply_markup=get_menu(user)
    )

    return go(MAIN_MENU, user_id)