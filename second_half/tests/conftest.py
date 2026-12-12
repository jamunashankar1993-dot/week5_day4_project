import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security import DB_PATH
from app.dependencies import get_llm_client


class FakeLLM:
    async def ainvoke(self, message):
        class Result:
            content = f"Fake response: You said {message}"
        return Result()


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("USER1_API_KEY", "first-user-test-key-2026")
    monkeypatch.setenv("USER2_API_KEY", "second-user-test-key-2026")

    import app.security as security
    monkeypatch.setattr(
        security, "DB_PATH", tmp_path / "test_api_keys.db"
    )

    app.dependency_overrides[get_llm_client] = lambda: FakeLLM()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def valid_key():
    return "first-user-test-key-2026"