from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.interaction_agent import InteractionAgent
from app.db.database import SessionLocal
from app.db.models import Interaction
from app.schemas.interaction import (
    ChatMessageRequest,
    ChatMessageResponse,
    SaveInteractionRequest,
    SaveInteractionResponse,
    ToolEvent,
)

router = APIRouter(prefix="/api", tags=["hcp-crm"])
agent = InteractionAgent()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/agent/message", response_model=ChatMessageResponse)
def process_message(payload: ChatMessageRequest) -> ChatMessageResponse:
    result = agent.process(
        user_message=payload.message,
        draft=payload.draft.model_dump(mode="json"),
        session_id=payload.session_id,
    )
    return ChatMessageResponse(
        assistant_message=result["assistant_message"],
        session_id=result["session_id"],
        draft=result["draft"],
        tool_events=[ToolEvent(**event) for event in result["tool_events"]],
    )


@router.post("/interactions/save", response_model=SaveInteractionResponse)
def save_interaction(
    payload: SaveInteractionRequest,
    db: Session = Depends(get_db),
) -> SaveInteractionResponse:
    draft = payload.draft
    row = Interaction(
        hcp_name=draft.hcp_name,
        interaction_type=draft.interaction_type,
        interaction_date=draft.interaction_date,
        interaction_time=draft.interaction_time,
        attendees=", ".join(draft.attendees),
        topics_discussed=draft.topics_discussed,
        materials_shared=", ".join(draft.materials_shared),
        sentiment=draft.sentiment,
        follow_up_action=draft.follow_up_action,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return SaveInteractionResponse(id=row.id, saved_at=row.created_at)
