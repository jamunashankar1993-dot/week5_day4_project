class FakeLLM:
    async def ainvoke(self, message):
        class Result:
            content = f"Fake response: You said {message}"

        return Result()


def get_llm_client():
    return FakeLLM()


def get_db():
    return None


def get_settings():
    return {"app_name": "Chat Application"}