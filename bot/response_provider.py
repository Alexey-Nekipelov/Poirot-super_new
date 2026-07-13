import random
from pathlib import Path

from .intents import Intent, Response
from .prompts import CANNED_RESPONSES, IDLE_PHRASES
from .settings import (
    IDLE_TEXT_PROBABILITY,
    INTENT_STICKERS,
    WELCOME_STICKER,
)


class ResponseProvider:
    def __init__(self, stickers_dir: Path) -> None:
        self._stickers_dir = stickers_dir

    def sticker_path(self, name: str) -> Path:
        return self._stickers_dir / f"{name}.png"

    def for_intent(self, intent: Intent, *, with_sticker: bool = True) -> Response:
        text = CANNED_RESPONSES.get(intent, "")
        sticker_name = INTENT_STICKERS.get(intent) if with_sticker else None
        sticker = self.sticker_path(sticker_name) if sticker_name else None
        return Response(text=text, sticker=sticker, intent=intent)

    def welcome(self) -> Response:
        return Response(
            text=CANNED_RESPONSES[Intent.GREETING],
            sticker=self.sticker_path(WELCOME_STICKER),
            intent=Intent.GREETING,
        )

    def idle(self) -> Response:
        if random.random() < IDLE_TEXT_PROBABILITY:
            return Response(
                text=random.choice(IDLE_PHRASES),
                sticker=None,
                intent=Intent.IDLE,
            )
        sticker_name = random.choice(list(INTENT_STICKERS.values()))
        return Response(
            text="",
            sticker=self.sticker_path(sticker_name),
            intent=Intent.IDLE,
        )

    def all_sticker_names(self) -> list[str]:
        return list(INTENT_STICKERS.values())
