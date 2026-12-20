from fastapi import APIRouter, Depends

from app.modules.chatbot.schemas import ChatbotMessage, ChatbotReply
from app.modules.chatbot.service import ChatbotService


router = APIRouter(prefix="/chatbot", tags=["Chatbot"])
chatbot_service = ChatbotService()


def get_chatbot_service() -> ChatbotService:
    return chatbot_service


@router.post(
    "/chat",
    response_model=ChatbotReply,
    responses={503: {"description": "Le serveur vLLM est indisponible."}},
)
async def chat(
    data: ChatbotMessage,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatbotReply:
    return ChatbotReply(answer=await service.answer(data.message))