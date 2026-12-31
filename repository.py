from database.models import ShortURL
from sqlalchemy import select

from sqlalchemy.exc import IntegrityError
from core.exceptions import SlugAlreadyExistsError
from sqlalchemy.ext.asyncio import AsyncSession

class ShortURLRepository:
    def __init__(self, session: AsyncSession):
        self._session = session
        
    # добавить логи 
    # мб реализовать select_for_update, фоновая задача по добавлению уникальных кодов, если их немного осталось 
    async def add_slug_to_database(
        self,
        slug: str,
        long_url: str,
    ):        
        new_slug = ShortURL(
            slug = slug,
            long_url=long_url
        )
        
        self._session.add(new_slug)
        
        # вдруг коллизия слагов, 
        try:
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise SlugAlreadyExistsError
        
        # обработать ошибки
            
    async def get_long_url_by_slug_from_database(
        self,
        slug: str
    )->str|None:
        
        query = select(ShortURL).filter_by(slug=slug)
        result = await self._session.execute(query)
        res = result.scalar_one_or_none()
        
        return res.long_url if res else None
    