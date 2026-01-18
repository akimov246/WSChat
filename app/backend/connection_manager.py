from fastapi import WebSocket
from fastapi.encoders import jsonable_encoder

from constants import SECRET_KEY, ALGORITHM
from jwt import decode, InvalidTokenError
from models import InternalType, ErrorType

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        if await self.get_current_user(websocket):
            self.active_connections.append(websocket)
            print(f"Количество подключений: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"Количество подключений: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

    @staticmethod
    async def get_current_user(websocket: WebSocket):
        token = websocket.cookies.get("access_token", "invalid_token")
        try:
            payload = decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            await websocket.send_json(jsonable_encoder(InternalType(username=payload.get("sub"))))
            return True
        except InvalidTokenError:
            await websocket.send_json(jsonable_encoder(ErrorType(reason="unauthorized")))
            await websocket.close()
