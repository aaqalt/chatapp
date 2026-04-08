from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from app.db.session import get_db
from app.db.models import ChatRoom, User
from pydantic import BaseModel
from app.api.deps import get_current_user

router = APIRouter()

class RoomCreate(BaseModel):
    name: str
    description: str

@router.post("/rooms")
async def create_room(
        room: RoomCreate,
        db: AsyncSession = Depends(get_db),
        user: User = Depends(get_current_user)
):
    new_room = ChatRoom(name=room.name, description=room.description)
    db.add(new_room)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Room name already exists")
    await db.refresh(new_room)
    return new_room