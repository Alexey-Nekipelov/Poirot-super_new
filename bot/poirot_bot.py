from pathlib import Path

from .gemini_client import GeminiClient
from .intent_detector import IntentDetector
from .intents import Intent, Response
from .prompts import INTENT_HINTS
from .response_provider import ResponseProvider
from .settings import CANNED_ONLY_INTENTS, CURIOSITY_STICKER


class PoirotBot:
    def __init__(
        self,
        detector: IntentDetector,
        provider: ResponseProvider,
        gemini: GeminiClient,
        stickers_dir: Path,
    ) -> None:
        self._detector = detector
        self._provider = provider
        self._gemini = gemini
        self._stickers_dir = stickers_dir

    def get_welcome(self) -> Response:
        return self._provider.welcome()

    def get_idle(self) -> Response:
        return self._provider.idle()

    async def handle_message(self, text: str, *, chat_id: int) -> Response:
        intent = self._detector.detect(text)

        if intent in CANNED_ONLY_INTENTS:
            return self._provider.for_intent(intent)

        hint = INTENT_HINTS.get(intent, "")
        ai_text = await self._gemini.reply(chat_id, text, hint)
        sticker = None
        if intent == Intent.CURIOSITY:
            sticker = self._provider.sticker_path(CURIOSITY_STICKER)
        return Response(text=ai_text, sticker=sticker, intent=intent)
