# HCP Connect AI

HCP Connect AI is an AI-first CRM Log Interaction module for life-science field representatives. It lets a representative log an HCP interaction through either a structured form or a conversational AI assistant.

## Assignment requirements covered

- React UI with Redux Toolkit state management
- FastAPI and SQLAlchemy backend
- PostgreSQL database support
- LangGraph workflow with Groq LLM routing (`gemma2-9b-it`)
- Google Inter font
- Structured and conversational interaction logging

## LangGraph sales tools

1. **Log Interaction**: saves interaction data, creates a concise summary, and extracts key entities.
2. **Edit Interaction**: modifies an existing interaction outcome using its interaction ID.
3. **Get HCP Profile**: retrieves HCP specialty, institution, tier, and recent interaction history.
4. **Create Follow-up**: creates an action for an HCP with a due date.
5. **Fetch Product Materials**: returns approved product-material references for the representative.

The LangGraph graph is in `backend/app/agent/graph.py`. With a `GROQ_API_KEY`, Groq selects the appropriate tool from natural-language input. A deterministic fallback keeps the demo working if a key is unavailable.

## Features

- HCP, interaction type, date, time, attendees, and topics
- Materials shared and samples distributed
- Observed HCP sentiment
- Outcome and follow-up actions
- Voice-note consent field
- AI interaction copilot and conversational chat
- Seeded fictional HCP records for demonstration

## Project structure

```text
backend/
  app/
    agent/graph.py       LangGraph agent and five CRM tools
    main.py              FastAPI routes and database initialization
    models.py            SQLAlchemy database models
    schemas.py           API validation models
    services.py          CRM data operations
frontend/
  src/
    components/          Log screen, AI assistant, activity list
    store/               Redux Toolkit state and API calls
    App.jsx              Application shell
docker-compose.yml       Optional PostgreSQL container
```

## Run the project

### Prerequisites

- Node.js 18 or newer
- Python 3.14 (or Python 3.12/3.13)
- PostgreSQL 16 or Docker Desktop

### 1. Configure PostgreSQL

Create a database named `hcp_connect` in PostgreSQL. In `backend/.env`, set your real password:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/hcp_connect
GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=gemma2-9b-it
FRONTEND_ORIGIN=http://localhost:5173
```

Alternatively, run the included Docker PostgreSQL service:

```powershell
docker compose up -d db
```

Then use:

```env
DATABASE_URL=postgresql+psycopg://hcp_user:hcp_password@localhost:5432/hcp_connect
```

### 2. Start the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

The API starts at `http://localhost:8000`; API documentation is at `http://localhost:8000/docs`.

### 3. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

## Demo flow for the video

1. Show the structured Log HCP Interaction form and its field-rep fields.
2. Log an interaction for Dr. Aisha Sharma.
3. Show the new entry under Recent interactions.
4. Open Conversational AI and demonstrate Get HCP Profile.
5. Ask the assistant to log an interaction, create a follow-up, and find CardioZen materials.
6. Use an interaction ID to demonstrate Edit Interaction.
7. Explain `graph.py`, Redux state in `frontend/src/store`, and PostgreSQL models.

## Security note

Never commit `.env`, database files, API keys, passwords, `node_modules`, or `.venv`. They are excluded by `.gitignore`.
