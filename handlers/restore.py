# Восстановление состояния пользователя после перезапуска бота

from telegram import Update
from telegram.ext import ContextTypes

from models.storage import Storage
from keyboards.keyboards import get_menu
from states import MAIN_MENU
from utils.helpers import go

storage = Storage()

# Словарь обработчиков состояний
# Заполняется в main.py, защита от циклических импортов
STATE_HANDLERS = {}


async def restore_state(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Восстановление состояния пользователя после перезапуска бота
    """

    user_id = str(update.effective_user.id)

    state = storage.get_state(user_id)

    handler = STATE_HANDLERS.get(state)

    if handler:
        return await handler(update, context)

    user = storage.get_user(user_id)

    if user:

        await update.message.reply_text(
            "Главное меню:",
            reply_markup=get_menu(user)
        )

        return go(MAIN_MENU, user_id)

    await update.message.reply_text(
        "Введи /start"
    )

    return MAIN_MENU