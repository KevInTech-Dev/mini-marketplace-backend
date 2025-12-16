from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.deps import get_db, get_current_user
from app.models.message import Conversation, Message
from app.models.user import User
from app.models.service import Service
from app.schemas.message import MessageCreate, MessageResponse, ConversationResponse, MessageListResponse
from datetime import datetime
from typing import Dict, List
from jose import jwt
from app.core.config import settings

router = APIRouter(prefix="/messages", tags=["Messages"])

# REST endpoints
@router.post("/send", response_model=MessageResponse)
def send_message(payload: MessageCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Determine or create conversation
    conv = None
    if payload.conversation_id:
        conv = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation non trouvée")
    else:
        if not payload.receiver_id:
            raise HTTPException(status_code=400, detail="receiver_id requis si conversation_id absent")
        # try to find existing conversation between users and optional service
        conv = db.query(Conversation).filter(
            ((Conversation.user1_id == current_user.id) & (Conversation.user2_id == payload.receiver_id)) |
            ((Conversation.user1_id == payload.receiver_id) & (Conversation.user2_id == current_user.id))
        )
        if payload.service_id:
            conv = conv.filter(Conversation.service_id == payload.service_id)
        conv = conv.first()
        if not conv:
            conv = Conversation(user1_id=current_user.id, user2_id=payload.receiver_id, service_id=payload.service_id)
            db.add(conv)
            db.commit()
            db.refresh(conv)

    # create message
    receiver = payload.receiver_id
    if not receiver:
        # infer receiver from conversation
        receiver = conv.user1_id if conv.user2_id == current_user.id else conv.user2_id
    msg = Message(conversation_id=conv.id, sender_id=current_user.id, receiver_id=receiver, content=payload.content, is_read=False, created_at=datetime.utcnow())
    db.add(msg)
    db.commit()
    db.refresh(msg)

    return msg

@router.get("/conversations", response_model=List[ConversationResponse])
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = db.query(Conversation).filter(((Conversation.user1_id == current_user.id) | (Conversation.user2_id == current_user.id))).all()
    res = []
    for c in convs:
        last_msg = db.query(Message).filter(Message.conversation_id == c.id).order_by(Message.created_at.desc()).first()
        unread = db.query(Message).filter(Message.conversation_id == c.id, Message.receiver_id == current_user.id, Message.is_read == False).count()
        item = ConversationResponse(
            id=c.id,
            user1_id=c.user1_id,
            user2_id=c.user2_id,
            service_id=c.service_id,
            last_message=last_msg,
            unread_count=unread,
            created_at=c.created_at,
            updated_at=c.updated_at
        )
        res.append(item)
    return res

@router.get("/conversations/{conversation_id}/messages", response_model=MessageListResponse)
def get_messages(conversation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation non trouvée")
    if current_user.id not in (conv.user1_id, conv.user2_id):
        raise HTTPException(status_code=403, detail="Accès refusé")
    msgs = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()).all()
    return {"messages": msgs}

@router.post("/conversations/{conversation_id}/mark-read")
def mark_read(conversation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation non trouvée")
    if current_user.id not in (conv.user1_id, conv.user2_id):
        raise HTTPException(status_code=403, detail="Accès refusé")
    updated = db.query(Message).filter(Message.conversation_id == conversation_id, Message.receiver_id == current_user.id, Message.is_read == False).update({"is_read": True})
    db.commit()
    return {"updated": updated}

@router.get("/unread-count")
def unread_count(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = db.query(Message).filter(Message.receiver_id == current_user.id, Message.is_read == False).count()
    return {"unread_count": count}

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, conversation_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.setdefault(conversation_id, []).append(websocket)

    def disconnect(self, conversation_id: int, websocket: WebSocket):
        if conversation_id in self.active_connections:
            self.active_connections[conversation_id].remove(websocket)
            if not self.active_connections[conversation_id]:
                del self.active_connections[conversation_id]

    async def broadcast(self, conversation_id: int, message: dict):
        conns = self.active_connections.get(conversation_id, [])
        for connection in conns:
            await connection.send_json(message)

manager = ConnectionManager()

@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(websocket: WebSocket, conversation_id: int, token: str = None):
    # token must be provided as query param: ?token=Bearer%20xxx or ?token=xxx
    if token is None:
        await websocket.close(code=1008)
        return
    # normalize token
    if token.startswith("Bearer "):
        token = token.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(payload.get("sub"))
    except Exception:
        await websocket.close(code=1008)
        return

    # verify conversation and participant
    db = next(get_db())
    try:
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if not conv or user_id not in (conv.user1_id, conv.user2_id):
            await websocket.close(code=1008)
            return
    finally:
        try:
            db.close()
        except Exception:
            pass

    await manager.connect(conversation_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # expected data: {"content": "..."}
            content = data.get("content")
            if not content:
                continue
            # persist message
            db = next(get_db())
            try:
                receiver = conv.user1_id if conv.user2_id == user_id else conv.user2_id
                msg = Message(conversation_id=conversation_id, sender_id=user_id, receiver_id=receiver, content=content, is_read=False, created_at=datetime.utcnow())
                db.add(msg)
                db.commit()
                db.refresh(msg)
            finally:
                try:
                    db.close()
                except Exception:
                    pass
            out = {
                "id": msg.id,
                "conversation_id": msg.conversation_id,
                "sender_id": msg.sender_id,
                "receiver_id": msg.receiver_id,
                "content": msg.content,
                "is_read": msg.is_read,
                "created_at": msg.created_at.isoformat()
            }
            await manager.broadcast(conversation_id, out)
    except WebSocketDisconnect:
        manager.disconnect(conversation_id, websocket)
