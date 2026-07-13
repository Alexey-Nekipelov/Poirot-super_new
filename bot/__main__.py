import asyncio
import logging
from html import escape

from aiogram import F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, Message

from .gemini_client import GeminiClient
from .intent_detector import IntentDetector
from .poirot_bot import PoirotBot
from .response_provider import ResponseProvider
from .scheduler import IdleScheduler
from .settings import CHANNEL_ID, LOG_FORMAT, STICKERS_DIR, bot, dp
from .stickers import ensure_stickers

logging.basicConfig(format=LOG_FORMAT, level=logging.INFO)
logger = logging.getLogger(__name__)

ensure_stickers(STICKERS_DIR)

poirot = PoirotBot(
    detector=IntentDetector(),
    provider=ResponseProvider(STICKERS_DIR),
    gemini=GeminiClient(),
    stickers_dir=STICKERS_DIR,
)
scheduler = IdleScheduler(CHANNEL_ID, poirot)


async def _send_response(message: Message, response) -> None:
    if response.text:
        await message.answer(escape(response.text))
    if response.sticker and response.sticker.exists():
        await message.answer_photo(FSInputFile(response.sticker))


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    scheduler.register_chat(message.chat.id)
    await _send_response(message, poirot.get_welcome())


@dp.message(F.text)
async def handle_text(message: Message) -> None:
    if not message.text:
        return
    scheduler.register_chat(message.chat.id)
    response = await poirot.handle_message(message.text, chat_id=message.chat.id)
    await _send_response(message, response)


async def on_startup() -> None:
    scheduler.start(bot)
    logger.info("Бот Пуаро запущен. Канал для idle: %s", CHANNEL_ID)


async def on_shutdown() -> None:
    await scheduler.stop()


async def main() -> None:
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
