import json

from langchain_core.tools import tool
from langchain_groq import ChatGroq

from app.agents.schemas import (
    ComplianceCheckResult,
    EditInteractionExtraction,
    FollowUpSuggestion,
    LogInteractionExtraction,
    MaterialsExtraction,
    SentimentExtraction,
)
from app.config import settings


def _llm(temperature: float = 0.0) -> ChatGroq:
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=temperature,
    )


@tool("log_interaction")
def log_interaction(note: str) -> str:
    """Extract structured CRM interaction details from a free-text field note."""
    model = _llm().with_structured_output(LogInteractionExtraction)
    result = model.invoke(
        f"""
        Extract structured data from this interaction note.
        Prefer ISO date format if explicit date exists.
        Use HH:MM format if a time is clearly present.
        For missing fields, return JSON null values, never the string "null".
        attendees, materials_shared, and samples_distributed must be arrays when present.
        Extract outcomes when commitments or agreements are mentioned.
        Input note: {note}
        """
    )
    return result.model_dump_json()


@tool("edit_interaction")
def edit_interaction(edit_request: str, current_draft_json: str) -> str:
    """Apply targeted edits to an existing interaction draft based on user correction text."""
    model = _llm().with_structured_output(EditInteractionExtraction)
    result = model.invoke(
        f"""
        You are updating a CRM interaction draft.
        Current draft JSON:
        {current_draft_json}

        User correction:
        {edit_request}

        Return only fields that should be changed in patch.
        For missing fields, return JSON null values, never the string "null".
        attendees, materials_shared, and samples_distributed must be arrays when present.
        """
    )
    return result.model_dump_json()


@tool("classify_sentiment")
def classify_sentiment(note: str) -> str:
    """Classify sentiment of the interaction as Positive, Neutral, or Negative."""
    model = _llm().with_structured_output(SentimentExtraction)
    result = model.invoke(
        f"""
        Classify sentiment of the following HCP interaction note.
        Allowed labels: Positive, Neutral, Negative.
        Note: {note}
        """
    )
    return result.model_dump_json()


@tool("extract_materials_shared")
def extract_materials_shared(note: str) -> str:
    """Identify brochures, samples, handouts, or materials shared during interaction."""
    model = _llm().with_structured_output(MaterialsExtraction)
    result = model.invoke(
        f"""
        Extract materials shared from this note.
        Normalize plural/singular material names.
        Note: {note}
        """
    )
    return result.model_dump_json()


@tool("suggest_follow_up")
def suggest_follow_up(note: str, current_draft_json: str) -> str:
    """Suggest next best sales follow-up action for field representative."""
    model = _llm(temperature=0.2).with_structured_output(FollowUpSuggestion)
    result = model.invoke(
        f"""
        Propose one concrete follow-up action for a life-sciences field rep.
        Interaction note: {note}
        Current draft JSON: {current_draft_json}
        Keep action operational and concise.
        """
    )
    return result.model_dump_json()


@tool("compliance_check")
def compliance_check(note: str) -> str:
    """Flag potential compliance concerns like adverse event signals and consent prompts."""
    model = _llm().with_structured_output(ComplianceCheckResult)
    result = model.invoke(
        f"""
        Review this interaction note for compliance cues.
        - has_adverse_event_signal: true if there are side-effect or safety issue mentions.
        - consent_needed_for_voice_summary: true if user asks to summarize from voice note.
        Note: {note}
        """
    )
    return json.dumps(result.model_dump())


def get_tools() -> list:
    return [
        log_interaction,
        edit_interaction,
        classify_sentiment,
        extract_materials_shared,
        suggest_follow_up,
        compliance_check,
    ]
