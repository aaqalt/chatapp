from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import User
from app.core import security
from pydantic import BaseModel

router = APIRouter()


class UserCreate(BaseModel):
    username: str
    password: str


@router.post("/register")
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if exists
    existing_user = await db.execute(select(User).where(User.username == user_data.username))
    if existing_user.scalars().first():
        raise HTTPException(status_code=400, detail="Username taken")

    new_user = User(
        username=user_data.username,
        hashed_password=security.get_password_hash(user_data.password)
    )
    db.add(new_user)
    await db.commit()
    return {"message": "User created"}


@router.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalars().first()

    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = security.create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}