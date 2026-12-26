from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: str
    api_key: str | None
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PredictionOut(BaseModel):
    gesture: str
    confidence: float
    latency_ms: float
    class Config:
        from_attributes = True

class PredictionRecord(BaseModel):
    id: int
    gesture: str
    confidence: float
    source: str
    created_at: datetime
    class Config:
        from_attributes = True

class StatsOut(BaseModel):
    total: int
    top_gestures: dict