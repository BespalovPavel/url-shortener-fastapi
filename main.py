from fastapi import FastAPI
from contextlib import asynccontextmanager
from core.handlers import handle_shortener_error
from core.exceptions import ShortenerBaseError
from routers import router 

@asynccontextmanager
async def lifespan(_app:FastAPI):
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(router)

app.add_exception_handler(ShortenerBaseError, handle_shortener_error)