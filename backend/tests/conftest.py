"""
Pytest fixtures for the test suite.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.core.security as security_module
from app.core.database import Base, get_db
from app.main import app

# Use an in-memory SQLite database for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# ---------------------------------------------------------------------------
# Swap out bcrypt for sha256_crypt in tests.
# bcrypt >= 4.1 broke passlib 1.7.x compatibility; sha256_crypt is fast and
# has no external C-extension issues, making it safe for the test environment.
# ---------------------------------------------------------------------------
_test_pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
security_module.pwd_context = _test_pwd_context


@pytest.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture()
async def db_session(test_engine) -> AsyncSession:
    TestSession = async_sessionmaker(bind=test_engine, expire_on_commit=False)
    async with TestSession() as session:
        yield session


@pytest.fixture()
async def client(db_session: AsyncSession) -> AsyncClient:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
