from fastapi import APIRouter, Body, Depends, HTTPException, status
from models import RegisterBody, UserDB
from typing import Annotated
from database import get_session
from sqlmodel import select, Session
from pwdlib import PasswordHash

auth_router = APIRouter()
password_hash = PasswordHash.recommended()

@auth_router.post("/register")
def register(credentials: Annotated[RegisterBody, Body()], session: Annotated[Session, Depends(get_session)]):
    statement = select(UserDB).where(UserDB.username == credentials.username)
    users = session.exec(statement).first()
    if users is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    username = credentials.username
    hashed_password = password_hash.hash(credentials.password)
    session.add(UserDB(username=username, hashed_password=hashed_password))
    session.commit()
    return {"status": True}
