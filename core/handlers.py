from core.exceptions import NoLongUrlFoundError, ShortenerBaseError, SlugAlreadyExistsError, SlugGenerationError
import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

EXCEPTION_MAP: dict[type[ShortenerBaseError], tuple[int, str]] = {
    NoLongUrlFoundError: (status.HTTP_404_NOT_FOUND, "Ссылка не существует"),
    SlugAlreadyExistsError: (status.HTTP_409_CONFLICT, "Такой слаг уже существует"),
    SlugGenerationError: (
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Не удалось сгенерировать ссылку",
    ),
}

async def handle_shortener_error(
    request: Request,
    exc: ShortenerBaseError,
) -> JSONResponse:
    status_code, public_message = EXCEPTION_MAP.get(
        type(exc),
        (status.HTTP_500_INTERNAL_SERVER_ERROR, "Внутренняя ошибка сервера"),
    )

    if status_code >= 500:
        logger.error(
            "Domain error: %s | path=%s | error_code=%s",
            str(exc),
            request.url.path,
            type(exc).__name__,
            exc_info=exc,
        )
    else:
        logger.warning(
            "Client error: %s | path=%s | error_code=%s",
            str(exc),
            request.url.path,
            type(exc).__name__,
        )

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": public_message,
            "error_code": type(exc).__name__,
            "path": request.url.path,
        },
    )