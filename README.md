# AI-First CRM HCP Module - Log Interaction Screen

This implementation delivers a split-screen AI-first CRM experience for life-sciences field reps:
- Left panel: Interaction form (read-only, AI-controlled)
- Right panel: Conversational assistant that drives all form updates

## 1. Technical Stack

- Frontend: React + Redux Toolkit + Vite
- Backend: FastAPI (Python)
- AI Agent Framework: LangGraph
- LLM Provider: Groq
- Primary Model: llama-3.3-70b-versatile
- Note: gemma2-9b-it is listed in original requirement but is now decommissioned on Groq.
- Database: PostgreSQL with SQLAlchemy
- Font: Google Inter

## 2. Core Workflow (AI-First)

1. User enters natural language in chat panel.
2. LangGraph agent selects tools based on intent.
3. Tools call Groq LLM to extract structured data or apply edits.
4. Backend merges tool outputs into interaction draft.
5. Frontend Redux state updates and auto-populates the left form.
6. Form stays read-only so users do not manually type into fields.
7. Save action persists the AI-updated interaction to PostgreSQL.

## 3. LangGraph Agent Role

The LangGraph agent is the orchestration layer that:
- Interprets user messages in a sales/HCP context.
- Routes messages to the right tool chain.
- Supports iterative updates (log then edit corrections).
- Returns both assistant narration and machine-readable draft updates.
- Enables traceability by returning tool events to the UI.

## 4. LangGraph Tools (Minimum 5 Implemented)

1. log_interaction (mandatory)
- Purpose: Extract initial structured interaction details from free text.
- Uses LLM structured output to populate fields like HCP name, date, sentiment, topics, materials.

2. edit_interaction (mandatory)
- Purpose: Apply targeted corrections without overwriting unaffected fields.
- Uses current draft plus correction message to produce a minimal patch.

3. classify_sentiment
- Purpose: Classify tone as Positive, Neutral, or Negative for CRM analytics.

4. extract_materials_shared
- Purpose: Detect brochures, samples, handouts shared during visit.

5. suggest_follow_up
- Purpose: Recommend next best action for field reps after interaction.

6. compliance_check
- Purpose: Flag possible compliance cues (adverse-event signal, voice-note consent needs).

## 5. Mandatory Scenarios Supported

Scenario A: Log via natural language
- Input: "Today I met Dr. Smith and discussed product X efficacy. The sentiment was positive, and I shared brochures."
- Output behavior:
  - hcp_name => Dr. Smith
  - interaction_date => today
  - sentiment => Positive
  - materials_shared => brochures

Scenario B: Edit via natural language
- Input: "Sorry, the name was actually Dr. John and the sentiment was negative."
- Output behavior:
  - update only hcp_name and sentiment
  - keep all other form fields unchanged

## 6. Project Structure

- backend/
  - app/main.py
  - app/api/routes.py
  - app/agents/interaction_agent.py
  - app/agents/tools.py
  - app/db/models.py
- frontend/
  - src/components/InteractionFormPanel.jsx
  - src/components/AssistantPanel.jsx
  - src/features/interaction/interactionSlice.js

## 7. One-Command Startup (Docker Compose)

1. Copy .env.example to .env at repository root.
2. Set your Groq key in .env:
- GROQ_API_KEY=<your-token>
3. Start all services from repository root:
- docker compose up --build

Services started:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- PostgreSQL: localhost:5432

Useful commands:
- Stop services: docker compose down
- Stop and remove DB volume: docker compose down -v
- View logs: docker compose logs -f

## 8. Manual Local Setup (Optional)

### Backend

1. Copy backend/.env.example to backend/.env
2. Set values:
- GROQ_API_KEY=<your-token>
- GROQ_MODEL=llama-3.3-70b-versatile
- DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/hcp_crm

3. Install and run:
- cd backend
- pip install -r requirements.txt
- uvicorn app.main:app --reload --port 8000

### Frontend

1. Copy frontend/.env.example to frontend/.env
2. Install and run:
- cd frontend
- npm install
- npm run dev

App URL: http://localhost:5173

## 9. API Endpoints

- GET /api/health
- POST /api/agent/message
  - Accepts chat message + current draft
  - Returns assistant response + updated draft + tool events
- POST /api/interactions/save
  - Saves current draft to PostgreSQL

## 10. Notes

- LangGraph and Groq LLM are used for extraction/editing logic (not hard-coded parsing).
- The left form is intentionally read-only to enforce AI-first behavior.
- Tool events are exposed in UI for transparency and debugging.
