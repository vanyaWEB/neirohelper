class UserState:
    """
    Простая структура для хранения данных пользователя.
    Не FSM. Используется чистым LLM-ботом.
    """

    def __init__(self):
        self.name = None
        self.age = None
        self.interest = None
        self.available_time = None

    def is_ready_to_forward(self) -> bool:
        """
        Проверяет, все ли данные собраны для отправки менеджеру.
        """
        return all([
            self.name,
            self.age,
            self.interest,
            self.available_time
        ])

    def to_dict(self) -> dict:
        """
        Преобразует данные в сериализуемый формат.
        """
        return {
            "name": self.name,
            "age": self.age,
            "interest": self.interest,
            "available_time": self.available_time,
        }

    @staticmethod
    def from_dict(data: dict):
        """
        Восстанавливает объект UserState из словаря.
        """
        state = UserState()
        state.name = data.get("name")
        state.age = data.get("age")
        state.interest = data.get("interest")
        state.available_time = data.get("available_time")
        return state
