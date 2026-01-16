from pydantic import BaseModel
from sqlmodel import SQLModel, Field

class UserDB(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str
    hashed_password: str

class Message(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    value: str
    user_id: int = Field(foreign_key="userdb.id")

class RegisterBody(BaseModel):
    username: str
    password: str