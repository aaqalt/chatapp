from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import Message, ChatRoom, User
from app.services.connection_manager import manager
from app.api.deps import get_current_user_ws

router = APIRouter()


@router.websocket("/ws/{room_id}")
async def websocket_endpoint(
        websocket: WebSocket,
        room_id: int,
        db: AsyncSession = Depends(get_db),
        user: User = Depends(get_current_user_ws)
):
    room_result = await db.execute(select(ChatRoom).where(ChatRoom.id == room_id))
    room = room_result.scalars().first()
    if room is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(room_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            content = data.get("content")
            if not content:
                await websocket.send_json({"error": "Message content is required"})
                continue

            new_msg = Message(
                content=content,
                user_id=user.id,
                room_id=room_id
            )
            db.add(new_msg)
            await db.commit()
            await db.refresh(new_msg)

            await manager.broadcast_to_room(room_id, {
                "user": user.username,
                "content": content,
                "timestamp": str(new_msg.timestamp)
            })

    except WebSocketDisconnect:
        manager.disconnect(room_id, websocket)
        await manager.broadcast_to_room(room_id, {
            "user": "System",
            "content": f"{user.username} left the chat"
        })
    except Exception:
        manager.disconnect(room_id, websocket)