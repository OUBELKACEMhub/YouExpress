from app.modules.chatbot.client import ChatbotClient


class ChatbotService:
    def __init__(self, client: ChatbotClient | None = None) -> None:
        self.client = client or ChatbotClient()

    async def answer(self, message: str) -> str:
        return await self.client.answer(message)