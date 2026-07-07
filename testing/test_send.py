import asyncio
import websockets
from pydantic import BaseModel


class Msg(BaseModel):
    action: str
    data: str


async def test():
    uri = "ws://localhost:8000/auth"
    async with websockets.connect(uri) as websocket:
        msg = Msg(action="link_add", data="Ekran1al;123")
        await websocket.send(form_socket_msg(msg))

        # response = await websocket.recv()
        # print(f"Сервер прислал: {response}")


def form_socket_msg(msg: Msg):
    return "#".join(msg.model_dump().values())


asyncio.run(test())
