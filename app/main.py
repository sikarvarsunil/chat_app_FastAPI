from typing import Dict, List, Optional
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(title="GenAI Chat App Backend", version="0.1.0")

# Allow all origins by default; adjust as needed in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


ALLOWED_ROLES = {"user", "assistant"}


# -----------------------
# In-memory data storage
# -----------------------
class Message(BaseModel):
    role: str = Field(description="Message role, 'user' or 'assistant'")
    content: str = Field(description="Text content of the message")


# session_store: session_id (int) -> {"session_user": str, "created_at": datetime}
session_store: Dict[int, Dict[str, object]] = {}

# chat_store: session_id (int) -> List[Message]
chat_store: Dict[int, List[Message]] = {}


@app.get("/")
def root() -> dict:
    return {"message": "GenAI Chat App Backend is running"}


# -----------------------
# Schemas
# -----------------------
class CreateSessionRequest(BaseModel):
    session_user: str


class CreateSessionResponse(BaseModel):
    session_id: int
    session_user: str
    created_at: datetime


class AddMessageRequest(BaseModel):
    role: str
    content: str


# -----------------------
# Endpoints
# -----------------------
@app.post("/sessions", response_model=CreateSessionResponse)
def create_session(body: CreateSessionRequest) -> CreateSessionResponse:
    # Normalize and validate username
    normalized_user = body.session_user.strip().lower()
    if not normalized_user:
        raise HTTPException(status_code=400, detail="session_user cannot be empty")

    session_id = len(session_store) + 1
    created_at = datetime.now(timezone.utc)
    session_store[session_id] = {
        "session_user": normalized_user,
        "created_at": created_at,
    }
    chat_store[session_id] = []

    return CreateSessionResponse(
        session_id=session_id,
        session_user=normalized_user,
        created_at=created_at,
    )


@app.post("/sessions/{session_id}/messages", response_model=Message)
def add_message(session_id: int, body: AddMessageRequest) -> Message:
    if session_id not in session_store:
        raise HTTPException(status_code=404, detail="Session not found")

    role = body.role.strip().lower()
    if role not in ALLOWED_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role. Must be 'user' or 'assistant'")

    message = Message(role=role, content=body.content)
    chat_store[session_id].append(message)
    return message


@app.get("/sessions/{session_id}/messages", response_model=List[Message])
def get_messages(session_id: int, role: Optional[str] = None) -> List[Message]:
    if session_id not in session_store:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = chat_store.get(session_id, [])
    if role is None:
        return messages

    role_normalized = role.strip().lower()
    if role_normalized not in ALLOWED_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role filter. Use 'user' or 'assistant'")

    return [m for m in messages if m.role == role_normalized]


# -----------------------
# Healthcheck
# -----------------------
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


