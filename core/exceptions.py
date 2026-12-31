class ShortenerBaseError(Exception):
    default_message: str = "Внутренняя ошибка сервиса"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.default_message)


class NoLongUrlFoundError(ShortenerBaseError):
    default_message = "Ссылка не существует"


class SlugAlreadyExistsError(ShortenerBaseError):
    default_message = "Такой слаг уже существует"


class SlugGenerationError(ShortenerBaseError):
    default_message = "Не удалось сгенерировать уникальную ссылку"