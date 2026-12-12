from fastapi import APIRouter, Depends
from app.dependencies import get_llm_client
from app.security import verify_api_key

router = APIRouter()


@router.post("/chat")
async def chat(
    message: str,
    api_key: int = Depends(verify_api_key),
):
    llm = get_llm_client()
    result = await llm.ainvoke(message)

    return {
        "response": result.content
    }