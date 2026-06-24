from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db.models import Base
from app.db.session import AsyncSessionLocal, engine, get_db


def test_db_base_exists() -> None:
    assert Base is not None


def test_db_engine_and_session_factory_exist() -> None:
    assert engine is not None
    assert AsyncSessionLocal is not None


@pytest.mark.asyncio
async def test_get_db_yields_session(monkeypatch: pytest.MonkeyPatch) -> None:
    mock_session = MagicMock()
    mock_context = MagicMock()
    mock_context.__aenter__ = AsyncMock(return_value=mock_session)
    mock_context.__aexit__ = AsyncMock(return_value=None)
    monkeypatch.setattr("app.db.session.AsyncSessionLocal", lambda: mock_context)

    generator = get_db()
    session = await generator.__anext__()

    assert session is mock_session

    with pytest.raises(StopAsyncIteration):
        await generator.__anext__()
