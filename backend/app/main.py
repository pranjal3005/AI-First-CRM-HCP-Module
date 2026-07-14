from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, select, text
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, engine, get_db
from .models import HCP, Interaction
from .schemas import ChatRequest, ChatResponse, HCPOut, InteractionCreate, InteractionOut
from . import services
from .agent.graph import invoke

app = FastAPI(title="HCP Connect AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list({settings.frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"}),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def setup():
    Base.metadata.create_all(bind=engine)
    # Lightweight schema upgrade for demo databases created before the expanded
    # interaction screen was added. Production projects should use Alembic.
    existing = {column["name"] for column in inspect(engine).get_columns("interactions")}
    additions = {
        "interaction_time": "VARCHAR(10) DEFAULT ''",
        "attendees": "TEXT DEFAULT ''",
        "topics": "TEXT DEFAULT ''",
        "materials": "TEXT DEFAULT ''",
        "samples": "TEXT DEFAULT ''",
        "sentiment": "VARCHAR(30) DEFAULT 'Neutral'",
        "follow_up_actions": "TEXT DEFAULT ''",
        "voice_consent": "BOOLEAN DEFAULT FALSE",
    }
    with engine.begin() as connection:
        for name, definition in additions.items():
            if name not in existing:
                connection.execute(text(f"ALTER TABLE interactions ADD COLUMN {name} {definition}"))
    db = next(get_db())
    try: services.seed_data(db)
    finally: db.close()


@app.get("/api/health")
def health(): return {"status": "ok", "ai_mode": "LangGraph demo routing" if not settings.groq_api_key else "Groq configured"}


@app.get("/api/hcps", response_model=list[HCPOut])
def get_hcps(db: Session = Depends(get_db)):
    return db.scalars(select(HCP).order_by(HCP.name)).all()


@app.get("/api/interactions", response_model=list[InteractionOut])
def get_interactions(db: Session = Depends(get_db)):
    return db.scalars(select(Interaction).order_by(Interaction.created_at.desc()).limit(30)).all()


@app.post("/api/interactions", response_model=InteractionOut)
def log_form_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    if not db.get(HCP, payload.hcp_id): raise HTTPException(404, "HCP not found")
    return services.create_interaction(db, payload.model_dump())


@app.post("/api/agent/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    response = invoke(payload.message)
    return ChatResponse(answer=response.pop("answer"), tool_used=response.pop("tool_used"), data=response)
