from app.core.config import Settings


def test_resolved_openrouter_model_default() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        openrouter_model="",
    )
    assert settings.resolved_openrouter_model == "openrouter/auto"


def test_resolved_openrouter_model_explicit() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        openrouter_model="anthropic/claude-3.5-sonnet",
    )
    assert settings.resolved_openrouter_model == "anthropic/claude-3.5-sonnet"


def test_cors_origins_parses_multiple_values() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        backend_cors_origins="http://a.test, http://b.test ,",
    )
    assert settings.cors_origins == ["http://a.test", "http://b.test"]
