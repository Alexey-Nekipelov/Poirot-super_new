from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path


class Intent(Enum):
    GREETING = auto()
    FAREWELL = auto()
    GRATITUDE = auto()
    DISORDER = auto()
    USER_INSIGHT = auto()
    RUDENESS_LIE = auto()
    PERSONAL_STORY = auto()
    INVESTIGATION_SUCCESS = auto()
    CURIOSITY = auto()
    IMPATIENCE = auto()
    ANXIETY = auto()
    TECH_REQUEST = auto()
    GENERAL = auto()
    IDLE = auto()


@dataclass
class Response:
    text: str
    sticker: Path | None
    intent: Intent
