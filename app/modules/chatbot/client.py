import logging

import httpx

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError


logger = logging.getLogger(__name__)


class ChatbotClient:
    def __init__(
        self,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.transport = transport

    async def answer(self, message: str) -> str:
        if not settings.chatbot_api_url:
            raise ServiceUnavailableError(
                "L'URL du serveur vLLM n'est pas configuree.",
                code="CHATBOT_NOT_CONFIGURED",
            )

        headers: dict[str, str] = {}
        api_key = (
            settings.chatbot_api_key.get_secret_value()
            if settings.chatbot_api_key is not None
            else ""
        )
        if api_key:
            headers["Authorization"] = (
                f"Bearer {api_key}"
            )

        payload = {
            "model": settings.chatbot_model,
            "messages": [{"role": "user", "content": message}],
            "max_tokens": settings.chatbot_max_new_tokens,
            "temperature": 0.2,
        }
        try:
            async with httpx.AsyncClient(
                timeout=settings.chatbot_timeout_seconds,
                transport=self.transport,
            ) as client:
                response = await client.post(
                    settings.chatbot_api_url,
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "Le serveur vLLM a repondu avec le statut HTTP %s.",
                exc.response.status_code,
            )
            raise ServiceUnavailableError(
                "Le serveur vLLM a refuse ou echoue la requete.",
                code="CHATBOT_SERVER_ERROR",
                details={"upstream_status": exc.response.status_code},
            ) from exc
        except (httpx.RequestError, ValueError) as exc:
            logger.warning("Appel du serveur vLLM impossible.")
            raise ServiceUnavailableError(
                "Le serveur vLLM est indisponible ou a retourne une erreur.",
                code="CHATBOT_SERVER_ERROR",
            ) from exc

        choices = data.get("choices") if isinstance(data, dict) else None
        first_choice = choices[0] if isinstance(choices, list) and choices else None
        response_message = (
            first_choice.get("message") if isinstance(first_choice, dict) else None
        )
        answer = (
            response_message.get("content")
            if isinstance(response_message, dict)
            else None
        )
        if not isinstance(answer, str) or not answer.strip():
            raise ServiceUnavailableError(
                "Le serveur vLLM a retourne une reponse invalide.",
                code="CHATBOT_INVALID_RESPONSE",
            )
        return answer.strip()