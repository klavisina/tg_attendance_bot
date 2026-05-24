# Вспомогательные функции проекта

import datetime
from models.storage import Storage


# Хранилище данных
storage = Storage()


def get_academic_year_bounds(today: datetime.date):
    """
    Получение границ текущего учебного года
    """

    year = today.year

    # Если дата относится ко второму семестру
    if today.month <= 7:
        start = datetime.date(year - 1, 8, 1)
        end = datetime.date(year, 7, 31)

    # Если дата относится к первому семестру
    else:
        start = datetime.date(year, 8, 1)
        end = datetime.date(year + 1, 7, 31)

    return start, end


def go(state: int, user_id: str) -> int:
    """
    Сохранение состояния пользователя
    """

    storage.save_state(user_id, state)

    return state