from pydantic import BaseModel, Field
from typing import Optional


class HCPOut(BaseModel):
    id: int
    name: str
    specialty: str
    institution: str
    city: str
    tier: str
    class Config:
        from_attributes = True


class InteractionCreate(BaseModel):
    hcp_id: int
    channel: str
    interaction_date: str
    interaction_time: str = ""
    attendees: str = ""
    topics: str = ""
    materials: str = ""
    samples: str = ""
    sentiment: str = "Neutral"
    follow_up_actions: str = ""
    voice_consent: bool = False
    discussion: str = Field(min_length=3)
    outcome: str
    products: str = ""


class InteractionOut(InteractionCreate):
    id: int
    summary: str
    entities: str
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str = Field(min_length=2)


class ChatResponse(BaseModel):
    answer: str
    tool_used: Optional[str] = None
    data: dict = {}
