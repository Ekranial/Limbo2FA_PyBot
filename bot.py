import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandObject
from dotenv import load_dotenv
import server

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN не задан. Создайте .env на основе .env.example")
LINK_CODES = {}  # Временное хранилище в памяти: {код: ник}

# Сюда сервер запишет функцию отправки
send_to_plugin_callback = None

bot = Bot(token=TOKEN)
dp = Dispatcher()


@dp.message(Command("link"))
async def cmd_link(message: types.Message, command: CommandObject):
    code = command.args
    if not code:
        await message.answer("Использование: `/link [код]`", parse_mode="Markdown")
        return

    code = code.strip()
    if code in LINK_CODES:
        nick = LINK_CODES[code]
        # Вызываем подтверждение 2FA
        await send_2fa(message.chat.id, nick, code)
        # Удаляем код из памяти, чтобы нельзя было использовать дважды
        del LINK_CODES[code]
    else:
        await message.answer("Код неверный или устарел")


async def send_2fa(chat_id: int, nick: str, code: str):
    # 1. Отвечаем пользователю в Telegram
    await bot.send_message(chat_id, f"Успешно", parse_mode="Markdown")

    # 2. Отправляем сигнал в плагин через WebSocket
    # Формат сообщения: action#data
    # Например: auth_success#Ekran1al
    await server.send_to_plugin(f"auth_success#{nick}")
    print(f"Отправлен сигнал успеха для {nick}")


async def init():
    print("Бот запущен...")
    # Запускаем polling, который прекратится, как только закроется цикл
    try:
        await dp.start_polling(bot)
    except asyncio.CancelledError:
        print("Polling бота остановлен.")
    finally:
        await bot.session.close()