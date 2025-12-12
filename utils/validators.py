def is_valid_age(text: str) -> bool:
    """Проверка: возраст — число 14–80."""
    if not text.isdigit():
        return False
    age = int(text)
    return 14 <= age <= 80


def is_yes(text: str) -> bool:
    """Проверка утвердительного ответа."""
    yes_words = ["да", "ага", "конечно", "давай", "покажи", "хочу", "можно"]
    return text.lower().strip() in yes_words


def is_name(text: str) -> bool:
    """Имя должно быть буквенным."""
    return text.replace(" ", "").isalpha()
