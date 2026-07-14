from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


class HCP(Base):
    __tablename__ = "hcps"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    specialty: Mapped[str] = mapped_column(String(100))
    institution: Mapped[str] = mapped_column(String(180))
    city: Mapped[str] = mapped_column(String(100))
    tier: Mapped[str] = mapped_column(String(20), default="A")


class Interaction(Base):
    __tablename__ = "interactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    hcp_id: Mapped[int] = mapped_column(ForeignKey("hcps.id"), index=True)
    channel: Mapped[str] = mapped_column(String(40))
    interaction_date: Mapped[str] = mapped_column(String(20))
    interaction_time: Mapped[str] = mapped_column(String(10), default="")
    attendees: Mapped[str] = mapped_column(Text, default="")
    topics: Mapped[str] = mapped_column(Text, default="")
    materials: Mapped[str] = mapped_column(Text, default="")
    samples: Mapped[str] = mapped_column(Text, default="")
    sentiment: Mapped[str] = mapped_column(String(30), default="Neutral")
    follow_up_actions: Mapped[str] = mapped_column(Text, default="")
    voice_consent: Mapped[bool] = mapped_column(Boolean, default=False)
    discussion: Mapped[str] = mapped_column(Text)
    outcome: Mapped[str] = mapped_column(String(100))
    products: Mapped[str] = mapped_column(String(300), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    entities: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class FollowUp(Base):
    __tablename__ = "follow_ups"
    id: Mapped[int] = mapped_column(primary_key=True)
    hcp_id: Mapped[int] = mapped_column(ForeignKey("hcps.id"), index=True)
    task: Mapped[str] = mapped_column(Text)
    due_date: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30), default="Open")
