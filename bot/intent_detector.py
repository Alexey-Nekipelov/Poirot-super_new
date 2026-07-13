import re

from .intents import Intent
from .settings import INTENT_PATTERNS


class IntentDetector:
    """Rule-based детектор намерений пользователя."""

    def detect(self, text: str) -> Intent:
        normalized = self._normalize(text)

        for intent, pattern in INTENT_PATTERNS:
            if self._match_any(normalized, pattern):
                return intent

        return Intent.GENERAL

    @staticmethod
    def _normalize(text: str) -> str:
        return text.strip().lower()

    @staticmethod
    def _match_any(text: str, pattern: str) -> bool:
        return re.search(pattern, text, re.IGNORECASE) is not None
