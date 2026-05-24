# Клавиатуры бота

from telegram import ReplyKeyboardMarkup


def action_keyboard():
    """
    Клавиатура выбора действия при регистрации
    """

    return ReplyKeyboardMarkup(
        [
            ["Присоединиться к комнате"],
            ["Создать комнату"]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )


def student_menu():
    """
    Главное меню студента
    """

    return ReplyKeyboardMarkup(
        [
            ["📅 Расписание"],
            ["📊 Мои посещения"],
            ["👤 Профиль"]
        ],
        resize_keyboard=True
    )


def elder_menu():
    """
    Главное меню старосты
    """

    return ReplyKeyboardMarkup(
        [
            ["📅 Расписание"],
            ["📊 Мои посещения", "👥 Посещения группы"],
            ["👤 Профиль"]
        ],
        resize_keyboard=True
    )


def schedule_menu():
    """
    Меню расписания
    """

    return ReplyKeyboardMarkup(
        [
            ["Сегодня", "Завтра"],
            ["Неделя"],
            ["Определённая дата"],
            ["⬅ Назад"]
        ],
        resize_keyboard=True
    )


def attendance_menu():
    """
    Меню посещаемости
    """

    return ReplyKeyboardMarkup(
        [
            ["Отметить посещения"],
            ["Посмотреть мои посещения"],
            ["⬅ Назад"]
        ],
        resize_keyboard=True
    )


def attendance_day_menu():
    """
    Меню выбора дня посещаемости
    """

    return ReplyKeyboardMarkup(
        [
            ["Сегодня"],
            ["Вчера"],
            ["Определённая дата"],
            ["⬅ Назад"]
        ],
        resize_keyboard=True
    )


def group_attendance_day_menu():
    """
    Меню выбора даты посещаемости группы
    """

    return ReplyKeyboardMarkup(
        [
            ["Сегодня"],
            ["Вчера"],
            ["Определённая дата"],
            ["⬅ Назад"]
        ],
        resize_keyboard=True
    )


def attendance_mark_menu():
    """
    Меню отметки посещаемости
    """

    return ReplyKeyboardMarkup(
        [
            ["Присутствовал"],
            ["Отсутствовал"],
            ["Болел"],
            ["⬅ Назад"]
        ],
        resize_keyboard=True
    )


def get_menu(user: dict):
    """
    Получение главного меню по роли пользователя
    """

    return (
        elder_menu()
        if user["role"] == "elder"
        else student_menu()
    )