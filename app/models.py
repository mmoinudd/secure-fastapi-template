from pydantic import BaseModel

class Item(BaseModel):
    name: str 
    description: str | None = None
    price: float
    tax: float | None = None

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str | None = None
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str

class RegisterRequest(BaseModel):
    username: str
    password: str