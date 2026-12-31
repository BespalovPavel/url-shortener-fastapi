# from service import generate_short_url

# async def test_generate_short_url(session):
#     res = await generate_short_url("https://google.com", session)
#     assert type(res) is str
    
#     assert len(res) == 6


import pytest

from core.exceptions import NoLongUrlFoundError, SlugAlreadyExistsError, SlugGenerationError
from service import ShortURLService


class FakeShortURLRepo:
    def __init__(self, fail_times: int = 0) -> None:
        self.storage: dict[str, str] = {}
        self._fail_times = fail_times
        self.attempts = 0

    async def add_slug_to_database(self, slug: str, long_url: str) -> None:
        self.attempts += 1
        if self.attempts <= self._fail_times:
            raise SlugAlreadyExistsError()
        self.storage[slug] = long_url

    async def get_long_url_by_slug_from_database(self, slug: str) -> str | None:  
        return self.storage.get(slug)


async def test_generate_short_url() -> None:
    repo = FakeShortURLRepo()
    service = ShortURLService(repo)

    slug = await service.generate_short_url("https://google.com")

    assert isinstance(slug, str)
    assert len(slug) == 6
    assert repo.storage[slug] == "https://google.com"


async def test_generate_short_url_retries_on_collision() -> None:
    repo = FakeShortURLRepo(fail_times=2)
    service = ShortURLService(repo)

    slug = await service.generate_short_url("https://google.com")

    assert len(slug) == 6
    assert repo.attempts == 3


async def test_generate_short_url_raises_after_max_attempts() -> None:
    repo = FakeShortURLRepo(fail_times=5)
    service = ShortURLService(repo)

    with pytest.raises(SlugGenerationError):
        await service.generate_short_url("https://google.com")


async def test_get_url_by_slug_not_found() -> None:
    service = ShortURLService(FakeShortURLRepo())

    with pytest.raises(NoLongUrlFoundError):
        await service.get_url_by_slug("missing")