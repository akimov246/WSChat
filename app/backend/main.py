import uvicorn

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from auth import auth_router
from database import create_db_and_tables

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

app.include_router(auth_router)

if __name__ == '__main__':
    create_db_and_tables()
    uvicorn.run(app, host='0.0.0.0', port=8000)