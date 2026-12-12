from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_llm_client


class FakeLLM:
    async def ainvoke(self, message):
        class Result:
            content = f"Fake response: You said {message}"

        return Result()


app.dependency_overrides[get_llm_client] = lambda: FakeLLM()

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_chat():
    response = client.post(
        "/chat",
        params={"message": "Hello"},
        headers={"x-api-key": "first-user-test-key-2026"}
    )
    assert response.status_code == 200
    assert response.json()["response"] == "Fake response: You said Hello"
def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_chat_empty_message():
    response = client.post(
        "/chat",
        params={"message": ""},
        headers={"x-api-key": "first-user-test-key-2026"}
    )
    assert response.status_code in [200, 400, 422]


def test_chat_without_api_key():
    response = client.post(
        "/chat",
        params={"message": "Hello"}
    )
    assert response.status_code == 401


def test_chat_invalid_api_key():
    response = client.post(
        "/chat",
        params={"message": "Hello"},
        headers={"x-api-key": "wrong-test-key"}
    )
    assert response.status_code == 403


def test_chat_second_user_key():
    response = client.post(
        "/chat",
        params={"message": "Hello"},
        headers={"x-api-key": "second-user-test-key-2026"}
    )
    assert response.status_code == 200


def test_chat_response_format():
    response = client.post(
        "/chat",
        params={"message": "Test"},
        headers={"x-api-key": "first-user-test-key-2026"}
    )
    assert "response" in response.json()