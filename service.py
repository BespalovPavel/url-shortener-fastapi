# use case паттерн есть

from repository import ShortURLRepository
from shortener import generate_random_slug
from core.exceptions import NoLongUrlFoundError, SlugAlreadyExistsError, SlugGenerationError

class ShortURLService:
    def __init__(self, repo: ShortURLRepository):
        self._repo = repo

    async def generate_short_url(
        self,
        long_url: str,
    )->str:
        async def _generate_slug_and_add_to_db()->str:
            slug = generate_random_slug()
            await self._repo.add_slug_to_database(slug, long_url)
            return slug
        
        for attempt in range(5):
            try:
                slug = await _generate_slug_and_add_to_db()
                return slug
            except SlugAlreadyExistsError as ex:
                if attempt == 4:
                    raise SlugGenerationError from ex
            
        return slug
        
    async def get_url_by_slug(self, slug: str)-> str:
        long_url = await self._repo.get_long_url_by_slug_from_database(slug)
        
        if not long_url:
            raise NoLongUrlFoundError()
        
        return long_url
        # что возвращает если None
