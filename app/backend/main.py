import uvicorn

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware

from auth import auth_router
from database import create_db_and_tables
from connection_manager import ConnectionManager

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:63342"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

manager = ConnectionManager()

@app.websocket("/chat")
async def chat(websocket: WebSocket):
    await manager.connect(websocket)

    token = websocket.cookies.get("access_token")
    if not token:
        return
    try:
        while True:
            new_message = await websocket.receive_text()
            await manager.broadcast(new_message)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


app.include_router(auth_router)

if __name__ == '__main__':
    create_db_and_tables()
    uvicorn.run(app, host='localhost', port=8000)