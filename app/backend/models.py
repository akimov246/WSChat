from sqlmodel import SQLModel, Field
from pydantic import BaseModel

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str
    hashed_password: str

class Message(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    value: str
    user_id: int = Field(foreign_key="user.id")

class Credentials(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str

class InternalType(BaseModel):
    type: str = "internal"
    username: str

class ErrorType(BaseModel):
    type: str = "error"
    reason: str