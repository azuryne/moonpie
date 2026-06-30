from pydantic import BaseModel 

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class ThreadResponse(BaseModel):
    thread_id: str

class HistoryMessage(BaseModel):
    role: str
    content: str