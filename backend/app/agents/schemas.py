from pydantic import BaseModel, Field


class DraftPatch(BaseModel):
    hcp_name: str | None = None
    interaction_type: str | None = None
    interaction_date: str | None = None
    interaction_time: str | None = None
    attendees: list[str] | str | None = None
    topics_discussed: str | None = None
    materials_shared: list[str] | str | None = None
    samples_distributed: list[str] | str | None = None
    sentiment: str | None = None
    outcomes: str | None = None
    follow_up_action: str | None = None


class LogInteractionExtraction(BaseModel):
    summary: str = Field(description="Short summary of what was discussed.")
    patch: DraftPatch


class EditInteractionExtraction(BaseModel):
    edit_reasoning: str = Field(description="Why these fields were changed.")
    patch: DraftPatch


class SentimentExtraction(BaseModel):
    sentiment: str = Field(description="Positive, Neutral, or Negative")
    rationale: str


class MaterialsExtraction(BaseModel):
    materials_shared: list[str] = Field(default_factory=list)
    evidence: str


class FollowUpSuggestion(BaseModel):
    follow_up_action: str
    rationale: str


class ComplianceCheckResult(BaseModel):
    has_adverse_event_signal: bool
    consent_needed_for_voice_summary: bool
    compliance_note: str
