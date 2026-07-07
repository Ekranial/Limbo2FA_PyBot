import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uvicorn
from pydantic import BaseModel
import bot

app = FastAPI()

# Глобальная переменная для хранения активного сокета плагина
plugin_connection = None


class Msg(BaseModel):
    action: str
    data: str


@app.websocket("/auth")
async def websocket_handler(websocket: WebSocket):
    global plugin_connection
    await websocket.accept()

    # Запоминаем соединение, когда плагин подключился
    plugin_connection = websocket
    print("Плагин подключился. Готов к отправке подтверждений.")

    try:
        while True:
            data = await websocket.receive_text()
            asyncio.create_task(handle_data(data))
    except WebSocketDisconnect:
        plugin_connection = None
        print("Плагин отключился.")


# Функция-обертка для отправки сообщения в плагин
async def send_to_plugin(message: str):
    if plugin_connection:
        await plugin_connection.send_text(message)
    else:
        print("Ошибка: попытка отправить данные, но плагин не подключен!")


async def handle_data(data: str):
    data = data.split("#")
    msg = Msg(action=data[0], data=data[1])
    await handle_plugin_command(msg)


async def handle_plugin_command(msg: Msg):
    if msg.action == "link_add":
        await hadle_link_add(msg.data)


async def hadle_link_add(data: str):
    data = data.split(";")
    # data[1] - код, data[0] - ник
    bot.LINK_CODES[data[1]] = data[0]
    print(f"Код {data[1]} для игрока {data[0]} добавлен в память.")


# Добавляем событие для синхронизации остановки
stop_event = asyncio.Event()


async def init():
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, loop="asyncio")
    server_instance = uvicorn.Server(config)

    print("Сервер запущен на порту 8000...")

    # Запускаем сервер и ждем либо его завершения, либо сигнала stop_event
    server_task = asyncio.create_task(server_instance.serve())

    # Ждем, пока кто-то не вызовет stop_event.set()
    await stop_event.wait()

    print("Завершение работы сервера...")
    server_instance.should_exit = True
    await server_task
