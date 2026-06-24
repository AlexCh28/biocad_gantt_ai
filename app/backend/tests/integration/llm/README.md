# LLM integration tests

Интеграционные тесты с реальным вызовом OpenRouter. По умолчанию **не запускаются** (в т.ч. в CI). Подробнее о тестовой инфраструктуре backend: [README backend](../../README.md#тесты).

Place tests marked with `@pytest.mark.llm_integration` in this directory.

They are **skipped by default** and never run in CI.

Run manually only when you explicitly want to call a real OpenRouter API:

```bash
uv run pytest --run-llm -m llm_integration
```

Do not commit tests that call OpenRouter without the `llm_integration` marker.
