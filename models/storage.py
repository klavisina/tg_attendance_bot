# Работа с сохранением данных в JSON

import json
import random
import string
from pathlib import Path


# Папка для хранения данных
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Пути к JSON-файлам
USERS_FILE = DATA_DIR / "users.json"
ROOMS_FILE = DATA_DIR / "rooms.json"
SCHEDULE_FILE = DATA_DIR / "schedule.json"
ATTENDANCE_FILE = DATA_DIR / "attendance.json"


def ensure_json_file(path: Path):
    """
    Проверка существования и корректности файла
    """

    if not path.exists():
        path.write_text("{}", encoding="utf-8")
        return

    try:
        content = path.read_text(encoding="utf-8").strip()

        if not content:
            path.write_text("{}", encoding="utf-8")

    except:
        path.write_text("{}", encoding="utf-8")


def _read(path: Path) -> dict:
    """
    Чтение данных из файла
    """

    ensure_json_file(path)

    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    except:
        path.write_text("{}", encoding="utf-8")

        return {}


def _write(path: Path, data):
    """
    Запись данных в файл
    """

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class Storage:
    # Пользователи
    def get_all_users(self) -> dict:
        """
        Получение всех пользователей
        """

        return _read(USERS_FILE)

    def get_user(self, user_id: str) -> dict | None:
        """
        Получение пользователя по id
        """

        return self.get_all_users().get(str(user_id))

    def save_user(self, user: dict):
        """
        Сохранение пользователя
        """

        users = self.get_all_users()

        uid = str(user["id"])

        old_user = users.get(uid, {})

        users[uid] = {
            "name": user["name"],
            "room_id": user["room_id"],
            "role": user["role"],
            "state": old_user.get("state")
        }

        _write(USERS_FILE, users)

    def save_state(self, user_id: str, state: int):
        """
        Сохранение состояния пользователя
        """

        users = self.get_all_users()

        uid = str(user_id)

        if uid not in users:
            users[uid] = {}

        users[uid]["state"] = state

        _write(USERS_FILE, users)

    def get_state(self, user_id: str):
        """
        Получение состояния пользователя
        """

        user = self.get_user(user_id)

        if not user:
            return None

        return user.get("state")

    def get_users_by_room(self, room_id: str):
        """
        Получение всех пользователей комнаты
        """

        return [
            {**u, "id": uid}
            for uid, u in self.get_all_users().items()
            if u.get("room_id") == room_id
        ]

    def get_room_students(self, room_id: str):
        """
        Получение студентов комнаты
        """

        return [
            u for u in self.get_users_by_room(room_id)
            if u.get("role") == "student"
        ]

    # Комнаты
    def get_all_rooms(self):
        """
        Получение всех комнат
        """

        return _read(ROOMS_FILE)

    def get_room(self, room_id: str):
        """
        Получение комнаты по id
        """

        return self.get_all_rooms().get(room_id)

    def room_exists(self, room_id: str):
        """
        Проверка существования комнаты
        """

        return room_id in self.get_all_rooms()

    def generate_room_id(self):
        """
        Генерация уникального кода комнаты
        """

        rooms = self.get_all_rooms()

        while True:

            code = "".join(
                random.choices(
                    string.ascii_uppercase + string.digits,
                    k=6
                )
            )

            if code not in rooms:
                return code

    def create_room(self, room_id: str, group: str, owner_id: str):
        """
        Создание новой комнаты
        """

        rooms = self.get_all_rooms()

        rooms[room_id] = {
            "group": group,
            "owner_id": owner_id
        }

        _write(ROOMS_FILE, rooms)

    def user_owns_room(self, user_id: str):
        """
        Проверка владения комнатой
        """

        rooms = self.get_all_rooms()

        for room in rooms.values():

            if room["owner_id"] == str(user_id):
                return True

        return False

    # Расписание
    def get_schedule(self, group: str) -> dict:
        """
        Получение расписания
        """

        return _read(SCHEDULE_FILE)

    def save_schedule(self, group: str, schedule: dict):
        """
        Сохранение расписания группы
        """

        all_schedules = _read(SCHEDULE_FILE)

        all_schedules[group] = schedule

        _write(SCHEDULE_FILE, all_schedules)

    # Посещаемость
    def get_all_attendance(self) -> dict:
        """
        Получение всех данных посещаемости
        """

        return _read(ATTENDANCE_FILE)

    def save_attendance(
        self,
        user_id: str,
        date: str,
        lesson_index: int,
        status: str
    ):
        """
        Сохранение посещаемости пользователя
        """

        data = self.get_all_attendance()

        uid = str(user_id)

        data.setdefault(uid, {})
        data[uid].setdefault(date, {})

        data[uid][date][str(lesson_index)] = status

        _write(ATTENDANCE_FILE, data)

    def get_user_attendance(self, user_id: str) -> dict:
        """
        Получение посещаемости пользователя
        """

        return self.get_all_attendance().get(str(user_id), {})