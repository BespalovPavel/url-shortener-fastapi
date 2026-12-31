# from typing import AsyncGenerator

# from httpx import ASGITransport, AsyncClient

# from main import app
# from dependencies import get_session
# from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
# import pytest
# from database.models import Base

# engine = create_async_engine(
#     url = "sqlite+aiosqlite:///./test.db",
    
# )

# new_session = async_sessionmaker(bind=engine, expire_on_commit=False)


# async def get_test_session() -> AsyncGenerator[AsyncSession, None]:
#     async with new_session() as session:
#         yield session 
        
# app.dependency_overrides[get_session] = get_test_session

# @pytest.fixture(scope="session", autouse=True)
# async def setup_db():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.drop_all)
#         await conn.run_sync(Base.metadata.create_all)
        
# @pytest.fixture(scope="function")
# async def session():
#     async with new_session() as session:
#         yield session 

# @pytest.fixture(scope="session")
# async def ac() -> AsyncGenerator[AsyncClient, None]:
#     async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
#         yield ac


from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

from database.models import Base
from dependencies import get_session
from main import app


@pytest.fixture
async def session_factory() -> AsyncGenerator[async_sessionmaker[AsyncSession], None]:
    engine = create_async_engine(
        url="sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(bind=engine, expire_on_commit=False)
    try:
        yield factory
    finally:
        await engine.dispose()


@pytest.fixture
async def session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as db_session:
        yield db_session


@pytest.fixture
async def ac(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as db_session:
            yield db_session

    app.dependency_overrides[get_session] = override_get_session
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_session, None)