from typing import Annotated, AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import new_session
from repository import ShortURLRepository
from service import ShortURLService

# чистые фабрики 

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with new_session() as session:
        yield session

def get_short_url_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ShortURLRepository:
    return ShortURLRepository(session)

def get_short_url_service(
    repo: Annotated[ShortURLRepository, Depends(get_short_url_repo)],
) -> ShortURLService:
    return ShortURLService(repo)

ShortURLServiceDep = Annotated[ShortURLService, Depends(get_short_url_service)]