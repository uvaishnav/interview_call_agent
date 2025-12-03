from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class InterviewRequest(BaseModel):
    candidate_name: str
    skill: str
    experience_level: str
    phone_number: str

class InterviewSession(BaseModel):
    session_id: str
    candidate_name: str
    skill: str
    experience_level: str
    phone_number: str
    status: str
    created_at: datetime
    
class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime

class InterviewResult(BaseModel):
    session_id: str
    candidate_name: str
    transcript: List[Message]
    ai_analysis: str
    score: float
    is_interested: bool
    completed_at: datetime
