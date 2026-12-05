import logging
from typing import Annotated
from slowapi.util import get_remote_address
from slowapi import Limiter
from .models import Item, User, Token
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from .auth import authenticate_user, create_access_token, get_current_active_user, ACCESS_TOKEN_EXPIRE_MINUTES
from .models import RegisterRequest
from .db import create_user


logger = logging.getLogger('app')

limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}

@router.post("/items")
async def create_item(item: Item):
    return item

@router.post("/token")
@limiter.limit("5/minute")
async def login_for_access_token(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        logger.warning("Failed login attempt for user: %s", form_data.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    logger.info("Successful login for user: %s", user.username)
    return Token(access_token=access_token, token_type="bearer")

@router.get("/users/me")
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> User:
    logger.info("Fetching user information for: %s", current_user.username)
    return current_user

@router.get("/security")
async def security_status():
    return {
        "auth" : "enabled",
        "rate limiting" : "enabled",
        "logging" : "enabled",
        "CORS" : "enabled",
        "Security Headers": "enabled"}

@router.post("/register")
async def register_user(data: RegisterRequest):
    try:
        return create_user(data)
    except ValueError as e:
        logger.warning("Failed to register user: %s", data.username)
        raise HTTPException(status_code=400, detail=str(e))
    
