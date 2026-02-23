import sys
from pathlib import Path
import asyncio
import subprocess

import pytest
from httpx import AsyncClient
from sqlalchemy import text

# Ensure project root is on PYTHONPATH when running inside docker/CI
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402
from app.db.session import engine  # noqa: E402


def _run_migrations_sync() -> None:
    """Run Alembic migrations in a SAFE sync context.

    Important: Alembic async env uses asyncio.run(...). This MUST NOT be executed
    from inside a running event loop (e.g., inside async fixtures/tests).
    """
    subprocess.run(["alembic", "upgrade", "head"], check=True)


def pytest_sessionstart(session):
    # Runs before any tests and before asyncio event loop fixtures are engaged.
    _run_migrations_sync()


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def _truncate_db_between_tests():
    # Runs before each test
    yield
    # Runs after each test
    async with engine.begin() as conn:
        result = await conn.execute(
            text("""
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = current_schema()
                  AND tablename <> 'alembic_version'
            """)
        )
        tables = [row[0] for row in result.fetchall()]
        if tables:
            await conn.execute(
                text("TRUNCATE TABLE " + ", ".join(tables) + " RESTART IDENTITY CASCADE")
            )


@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test", follow_redirects=True) as ac:
        yield ac
