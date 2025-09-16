# GenAI Chat App Backend (FastAPI)

A minimal FastAPI backend for managing chat sessions and messages using in-memory storage.

## Requirements
- Python 3.10+

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
uvicorn app.main:app --reload
```

- Open interactive docs at `http://127.0.0.1:8000/docs`.

## Endpoints
- POST `/sessions` — create a new chat session
- POST `/sessions/{session_id}/messages` — add a message to the session
- GET `/sessions/{session_id}/messages` — list all messages in the session
- GET `/health` — health check

## API Examples

### Create a New Chat Session
Request:
```http
POST /sessions
Content-Type: application/json

{
  "session_user": "  AbC  "
}
```
Response (200):
```json
{
  "session_id": 1,
  "session_user": "abc",
  "created_at": "2025-06-30T16:05:00+00:00"
}
```
Notes:
- Username is trimmed and lowercased; empty usernames are rejected (400).
- `session_id = len(session_store) + 1`.

### Add a Message to a Session
Request:
```http
POST /sessions/1/messages
Content-Type: application/json

{
  "role": "user",
  "content": "What is AI?"
}
```
Response (200):
```json
{
  "role": "user",
  "content": "What is AI?"
}
```
Notes:
- `role` must be `user` or `assistant` (400 otherwise).
- Session must exist (404 otherwise).

### Get All Messages from a Session
Request:
```http
GET /sessions/1/messages
```
Response (200):
```json
[
  {"role": "user", "content": "Hello"},
  {"role": "assistant", "content": "Hi there!"}
]
```
With role filter:
```http
GET /sessions/1/messages?role=user
```
Response (200):
```json
[
  {"role": "user", "content": "Hello"}
]
```
Notes:
- Invalid role filter -> 400
- Missing session -> 404

## Testing
```bash
pytest -q
```

## Notes
- Data is stored in-memory and will reset on server restart.
