import jwt

from fastapi import APIRouter, Body, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm

from models import Credentials, User, UserOut, Token, InternalType
from typing import Annotated
from database import get_session
from sqlmodel import select, Session
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from constants import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

auth_router = APIRouter()
password_hash = PasswordHash.recommended()

@auth_router.post("/register", response_model=UserOut)
def register(credentials: Annotated[Credentials, Body()], session: Annotated[Session, Depends(get_session)]):
    statement = select(User).where(User.username == credentials.username)
    user_already_exists = session.exec(statement).first()
    if user_already_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    username = credentials.username
    hashed_password = password_hash.hash(credentials.password)
    new_user = User(username=username, hashed_password=hashed_password)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user


def authenticate_user(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        session: Annotated[Session, Depends(get_session)]
):
    statement = select(User).where(User.username == form_data.username)
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    if not password_hash.verify(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user

def create_access_token(user: User) -> Token:
    payload = {
        "sub": user.username,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    token = jwt.encode(
        payload=payload,
        key=SECRET_KEY,
        algorithm=ALGORITHM
    )
    return Token(access_token=token, token_type="bearer")

@auth_router.post("/login", response_model=InternalType)
def login(user: Annotated[User, Depends(authenticate_user)], response: Response):
    token = create_access_token(user)
    response.set_cookie(
        key="access_token",
        value=token.access_token,
        httponly=True
    )
    return InternalType(username=user.username)

