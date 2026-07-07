import asyncio
import signal
import sys
import bot
import server


def ask_exit():
    """Активирует событие остановки"""
    # Используем call_soon_threadsafe для безопасности потоков
    loop = asyncio.get_running_loop()
    loop.call_soon_threadsafe(server.stop_event.set)


async def main():
    # Настройка сигналов
    if sys.platform == "win32":
        signal.signal(signal.SIGINT, lambda s, f: ask_exit())
        signal.signal(signal.SIGTERM, lambda s, f: ask_exit())
    else:
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, ask_exit)

    tasks = [
        asyncio.create_task(server.init()),
        asyncio.create_task(bot.init())
    ]

    print("Система запущена. Ожидание сигналов...")

    # Ждем, пока кто-то вызовет остановку
    await server.stop_event.wait()

    print("\n[!] Начинаю плавную остановку всех сервисов...")

    # Отменяем все задачи
    for task in tasks:
        task.cancel()

    # Пытаемся подождать закрытия задач не более 2 секунд
    try:
        await asyncio.wait(tasks, timeout=2.0)
    except Exception as e:
        print(f"Ошибка при очистке: {e}")

    print("Процесс завершен. Принудительный выход.")
    # Принудительно завершаем выполнение интерпретатора
    sys.exit(0)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        # Подавляем лишние ошибки в консоли при выходе
        pass