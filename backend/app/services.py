from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import HCP, Interaction, FollowUp


MATERIALS = {
    "CardioZen": ["CardioZen prescribing information", "CardioZen dosing and administration guide"],
    "OncoRelief": ["OncoRelief clinical evidence summary", "OncoRelief patient support overview"],
}


def seed_data(db: Session):
    if db.scalar(select(HCP).limit(1)):
        return
    db.add_all([
        HCP(name="Dr. Aisha Sharma", specialty="Cardiologist", institution="CityCare Hospital", city="Mumbai", tier="A"),
        HCP(name="Dr. Rohan Mehta", specialty="Oncologist", institution="Hope Cancer Centre", city="Pune", tier="A"),
        HCP(name="Dr. Neha Iyer", specialty="Endocrinologist", institution="Wellness Clinic", city="Bengaluru", tier="B"),
    ])
    db.commit()


def summarize(discussion: str) -> tuple[str, str]:
    words = discussion.strip().split()
    summary = " ".join(words[:28]) + ("…" if len(words) > 28 else "")
    entities = ", ".join([x for x in ["CardioZen" if "cardiozen" in discussion.lower() else "", "dosing" if "dos" in discussion.lower() else "", "follow-up" if "follow" in discussion.lower() else ""] if x])
    return summary, entities or "No key entities detected"


def create_interaction(db: Session, payload: dict) -> Interaction:
    summary, entities = summarize(payload["discussion"])
    item = Interaction(**payload, summary=summary, entities=entities)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def interaction_dict(db: Session, item: Interaction) -> dict:
    hcp = db.get(HCP, item.hcp_id)
    return {"id": item.id, "hcp": hcp.name if hcp else "Unknown", "channel": item.channel, "date": item.interaction_date, "outcome": item.outcome, "summary": item.summary, "products": item.products}


def hcp_profile(db: Session, name: str) -> dict:
    hcp = db.scalar(select(HCP).where(HCP.name.ilike(f"%{name}%")))
    if not hcp:
        return {"error": f"No HCP found matching '{name}'"}
    interactions = db.scalars(select(Interaction).where(Interaction.hcp_id == hcp.id).order_by(Interaction.created_at.desc()).limit(5)).all()
    return {"id": hcp.id, "name": hcp.name, "specialty": hcp.specialty, "institution": hcp.institution, "city": hcp.city, "tier": hcp.tier, "recent_interactions": [interaction_dict(db, i) for i in interactions]}


def add_follow_up(db: Session, hcp_name: str, task: str, due_date: str) -> dict:
    profile = hcp_profile(db, hcp_name)
    if "error" in profile:
        return profile
    follow = FollowUp(hcp_id=profile["id"], task=task, due_date=due_date or str(date.today()))
    db.add(follow); db.commit(); db.refresh(follow)
    return {"id": follow.id, "hcp": profile["name"], "task": follow.task, "due_date": follow.due_date, "status": follow.status}
