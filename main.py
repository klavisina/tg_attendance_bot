from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters
)

from config import BOT_TOKEN

from handlers.registration import (
    start,
    enter_name,
    choose_action,
    enter_group,
    enter_room_code,
    help_command
)

from handlers.menu import handle_menu
from handlers.schedule import handle_schedule, handle_date
from handlers.attendance import (
    handle_attendance_menu,
    handle_attendance_day,
    handle_mark_attendance,
    handle_group_attendance_day
)

from handlers.restore import restore_state, STATE_HANDLERS

from states import (
    ENTERING_NAME,
    CHOOSING_ACTION,
    ENTERING_GROUP,
    ENTERING_ROOM_CODE,
    MAIN_MENU,
    SCHEDULE_MENU,
    ENTER_DATE,
    ATTENDANCE_MENU,
    ATTENDANCE_DAY_SELECT,
    MARKING_ATTENDANCE,
    GROUP_ATTENDANCE_DAY_SELECT
)


STATE_HANDLERS.update({
    MAIN_MENU: handle_menu,
    SCHEDULE_MENU: handle_schedule,
    ENTER_DATE: handle_date,
    ATTENDANCE_MENU: handle_attendance_menu,
    ATTENDANCE_DAY_SELECT: handle_attendance_day,
    MARKING_ATTENDANCE: handle_mark_attendance,
    GROUP_ATTENDANCE_DAY_SELECT: handle_group_attendance_day,
})


def main():
    """
    Запуск Telegram-бота
    """

    # Создание приложения бота
    app = Application.builder().token(BOT_TOKEN).build()

    # Основной обработчик диалога
    conv_handler = ConversationHandler(

        # Точки входа в диалог
        entry_points=[
            CommandHandler("start", start),
            CommandHandler("help", help_command)
        ],

        # Состояния и соответствующие обработчики
        states={

            # Регистрация пользователя
            ENTERING_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_name)
            ],

            CHOOSING_ACTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, choose_action)
            ],

            ENTERING_GROUP: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_group)
            ],

            ENTERING_ROOM_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_room_code)
            ],

            # Главное меню
            MAIN_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu)
            ],

            # Меню расписания
            SCHEDULE_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_schedule)
            ],

            ENTER_DATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_date)
            ],

            # Меню посещаемости
            ATTENDANCE_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_attendance_menu)
            ],

            ATTENDANCE_DAY_SELECT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_attendance_day)
            ],

            MARKING_ATTENDANCE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_mark_attendance)
            ],

            GROUP_ATTENDANCE_DAY_SELECT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_group_attendance_day)
            ],
        },

        # Обработчики отмены
        fallbacks=[],

        # Разрешение повторного входа
        allow_reentry=True,
    )

    # Подключение ConversationHandler
    app.add_handler(conv_handler)

    # Обработчик восстановления состояния пользователя
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, restore_state)
    )

    print("Bot started")

    # Запуск бота
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()