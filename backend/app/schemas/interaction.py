from datetime import date, datetime, time
from typing import Any

from pydantic import BaseModel, Field


class InteractionDraft(BaseModel):
    hcp_name: str = ""
    interaction_type: str = "Meeting"
    interaction_date: date | None = None
    interaction_time: time | None = None
    attendees: list[str] = Field(default_factory=list)
    topics_discussed: str = ""
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[str] = Field(default_factory=list)
    sentiment: str = "Neutral"
    outcomes: str = ""
    follow_up_action: str = ""


class ChatMessageRequest(BaseModel):
    message: str
    session_id: str | None = None
    draft: InteractionDraft = Field(default_factory=InteractionDraft)


class ToolEvent(BaseModel):
    tool_name: str
    payload: dict[str, Any]


class ChatMessageResponse(BaseModel):
    assistant_message: str
    session_id: str
    draft: InteractionDraft
    tool_events: list[ToolEvent] = Field(default_factory=list)


class SaveInteractionRequest(BaseModel):
    draft: InteractionDraft


class SaveInteractionResponse(BaseModel):
    id: int
    saved_at: datetime
