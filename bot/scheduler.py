import asyncio
import logging
from html import escape

from aiogram import Bot
from aiogram.types import FSInputFile

from .poirot_bot import PoirotBot
from .settings import IDLE_INTERVAL_SECONDS

logger = logging.getLogger(__name__)


class IdleScheduler:
    def __init__(self, channel_id: str, poirot: PoirotBot) -> None:
        self._channel_id = channel_id
        self._poirot = poirot
        self._task: asyncio.Task | None = None
        self._active_chats: set[int] = set()

    def register_chat(self, chat_id: int) -> None:
        self._active_chats.add(chat_id)

    def start(self, bot: Bot) -> None:
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._loop(bot))
            logger.info("Idle-планировщик запущен (интервал %s с)", IDLE_INTERVAL_SECONDS)

    async def stop(self) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _loop(self, bot: Bot) -> None:
        while True:
            await asyncio.sleep(IDLE_INTERVAL_SECONDS)
            await self._tick(bot)

    async def _tick(self, bot: Bot) -> None:
        response = self._poirot.get_idle()
        targets: set[int | str] = set(self._active_chats)
        if self._channel_id:
            targets.add(self._channel_id)

        for target in targets:
            try:
                await self._send(bot, target, response)
            except Exception:
                logger.exception("Idle-сообщение не отправлено в %s", target)

    @staticmethod
    async def _send(bot: Bot, chat_id: int | str, response) -> None:
        if response.text:
            await bot.send_message(chat_id=chat_id, text=escape(response.text))
        if response.sticker and response.sticker.exists():
            await bot.send_photo(chat_id=chat_id, photo=FSInputFile(response.sticker))
