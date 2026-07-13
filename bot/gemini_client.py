import logging
from collections import deque

from google.genai import types

from .prompts import (
    GEMINI_FALLBACK,
    INTENT_CONTEXT_TEMPLATE,
    POIROT_SYSTEM_PROMPT,
)
from .settings import (
    GEMINI_MAX_HISTORY,
    GEMINI_MAX_OUTPUT_TOKENS,
    GEMINI_TEMPERATURE,
    MODEL,
    genai_client,
)

logger = logging.getLogger(__name__)


class GeminiClient:
    def __init__(self) -> None:
        self._histories: dict[int, deque[types.Content]] = {}

    def _history(self, chat_id: int) -> deque[types.Content]:
        if chat_id not in self._histories:
            self._histories[chat_id] = deque(maxlen=GEMINI_MAX_HISTORY)
        return self._histories[chat_id]

    async def reply(self, chat_id: int, user_text: str, intent_hint: str = "") -> str:
        history = self._history(chat_id)
        prompt = (
            INTENT_CONTEXT_TEMPLATE.format(hint=intent_hint, text=user_text)
            if intent_hint
            else user_text
        )

        contents = [
            *history,
            types.Content(role="user", parts=[types.Part(text=prompt)]),
        ]

        try:
            response = await genai_client.aio.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=POIROT_SYSTEM_PROMPT,
                    temperature=GEMINI_TEMPERATURE,
                    max_output_tokens=GEMINI_MAX_OUTPUT_TOKENS,
                ),
            )
            text = (response.text or "").strip()
            if not text:
                return GEMINI_FALLBACK

            history.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
            history.append(types.Content(role="model", parts=[types.Part(text=text)]))
            return text
        except Exception:
            logger.exception("Gemini API error")
            return GEMINI_FALLBACK
