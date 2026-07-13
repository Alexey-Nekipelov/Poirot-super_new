import json
import os
from pathlib import Path

from dotenv import load_dotenv

from .intents import Intent

# --- Пути ---

ROOT = Path(__file__).resolve().parent.parent
STICKERS_DIR = ROOT / "assets" / "stickers"

# --- Стикеры ---

REQUIRED_STICKERS: tuple[str, ...] = (
    "privetstvie",
    "proshchanie",
    "gordost",
    "udovletvorenie",
    "razdrazhenie",
    "otvraschenie",
    "lyubopytstvo",
    "sochuvstvie",
    "pechal",
    "torzhestvo",
    "neteprenie",
    "trevoga",
)

INTENT_STICKERS: dict[Intent, str] = {
    Intent.GREETING: "privetstvie",
    Intent.FAREWELL: "proshchanie",
    Intent.GRATITUDE: "udovletvorenie",
    Intent.DISORDER: "razdrazhenie",
    Intent.USER_INSIGHT: "gordost",
    Intent.RUDENESS_LIE: "otvraschenie",
    Intent.PERSONAL_STORY: "sochuvstvie",
    Intent.INVESTIGATION_SUCCESS: "torzhestvo",
    Intent.CURIOSITY: "lyubopytstvo",
    Intent.IMPATIENCE: "neteprenie",
    Intent.ANXIETY: "trevoga",
}

CURIOSITY_STICKER = "lyubopytstvo"
WELCOME_STICKER = "privetstvie"

# --- Логика намерений ---

CANNED_ONLY_INTENTS: frozenset[Intent] = frozenset(
    {
        Intent.GREETING,
        Intent.FAREWELL,
        Intent.GRATITUDE,
        Intent.DISORDER,
        Intent.USER_INSIGHT,
        Intent.RUDENESS_LIE,
        Intent.PERSONAL_STORY,
        Intent.INVESTIGATION_SUCCESS,
        Intent.TECH_REQUEST,
        Intent.IMPATIENCE,
        Intent.ANXIETY,
    }
)

INTENT_PATTERNS: tuple[tuple[Intent, str], ...] = (
    (
        Intent.GREETING,
        r"\b(привет|здравств|добр(ый|ое|ая|ого)\s+(день|утро|вечер|ноч)"
        r"|bonjour|salut|hello|hi)\b",
    ),
    (Intent.FAREWELL, r"\b(пока|прощай|до\s+свидан|увидимся|au\s+revoir|bye|goodbye)\b"),
    (Intent.GRATITUDE, r"\b(спасибо|благодар|merci|thanks|thank\s+you)\b"),
    (
        Intent.DISORDER,
        r"\b(ошибк|ошибка|баг|bug|exception|traceback|сломал|не\s+работ"
        r"|хаос|беспоряд|barbar|крив|кос|mess|disorder|crash)\b",
    ),
    (
        Intent.USER_INSIGHT,
        r"\b(понял|догадал|кажется|наверное|вероятно|полагаю|это\s+потому"
        r"|я\s+думаю\s+что|insight|figured\s+out)\b",
    ),
    (
        Intent.RUDENESS_LIE,
        r"\b(идиот|дурак|туп|отстан|заткн|fuck|shit|бля|хер|"
        r"вр[её]ш|лжеш|лж[её]ш|обман|наврал|bullshit|liar)\b",
    ),
    (
        Intent.PERSONAL_STORY,
        r"\b(мне\s+плохо|устал|устала|депресс|одинок|расстро"
        r"|проблем[аы]\s+в\s+жизн|не\s+могу\s+больше|плачу|горю|"
        r"болит\s+душ|тяжел|тяжело|жалоб)\b",
    ),
    (
        Intent.INVESTIGATION_SUCCESS,
        r"\b(решил|решила|готово|done|fixed|наш[её]л|нашла|разгадал"
        r"|case\s+closed|раскрыл|успех|получилось|исправил)\b",
    ),
    (
        Intent.TECH_REQUEST,
        r"\b(код|code|python|javascript|docker|api|sql|git|deploy"
        r"|программ|script|функци|class|import|npm|pip)\b",
    ),
    (
        Intent.CURIOSITY,
        r"\b(почему|зачем|как\s+так|интересно|противореч|"
        r"странн|why|how|explain|объясни)\b",
    ),
    (Intent.IMPATIENCE, r"\b(повтор|уже\s+говорил|снова\s+то\s+же|опять\s+то\s+же|again)\b"),
    (Intent.ANXIETY, r"\b(подозрит|тревож|беспоко|worried|suspicious|alarm)\b"),
)

# --- Gemini ---

GEMINI_MAX_HISTORY = 12
GEMINI_TEMPERATURE = 0.85
GEMINI_MAX_OUTPUT_TOKENS = 512
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"

# --- Idle-планировщик ---

IDLE_TEXT_PROBABILITY = 0.5
DEFAULT_IDLE_INTERVAL_SECONDS = 2 * 60 * 60
MIN_IDLE_INTERVAL_SECONDS = 60

# --- Прочее ---

DEFAULT_CHANNEL_ID = "@alex_sanchez89"
DEFAULT_EMOJIS: dict[str, str] = {}
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# --- Переменные окружения и инициализация ---

load_dotenv(ROOT / ".env")
load_dotenv(ROOT / ".env.txt")

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from google import genai

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_ID = os.getenv("CHANNEL_ID", DEFAULT_CHANNEL_ID)
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if not BOT_TOKEN:
    print("Укажи BOT_TOKEN (в .env для Docker или в переменных окружения)!")
    raise SystemExit(1)
if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key":
    print("Укажи действующий GEMINI_API_KEY!")
    raise SystemExit(1)

try:
    CUSTOM_EMOJIS = json.loads(os.getenv("CUSTOM_EMOJIS", json.dumps(DEFAULT_EMOJIS)))
except json.JSONDecodeError:
    CUSTOM_EMOJIS = DEFAULT_EMOJIS

genai_client = genai.Client(api_key=GEMINI_API_KEY)
MODEL = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

try:
    IDLE_INTERVAL_SECONDS = max(
        MIN_IDLE_INTERVAL_SECONDS,
        int(os.getenv("IDLE_INTERVAL_SECONDS", str(DEFAULT_IDLE_INTERVAL_SECONDS))),
    )
except ValueError:
    print("IDLE_INTERVAL_SECONDS должен быть числом (секунды)!")
    raise SystemExit(1)
