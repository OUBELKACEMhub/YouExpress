from pydantic import BaseModel, Field


class ChatbotMessage(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000,
        examples=["Que signifie le statut EN_TRANSIT ?"],
    )


class ChatbotReply(BaseModel):
    answer: str