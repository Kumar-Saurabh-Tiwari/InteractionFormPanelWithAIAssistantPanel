import json
import uuid
from typing import Annotated, Any, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from app.agents.tools import get_tools
from app.config import settings


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    draft: dict[str, Any]


class InteractionAgent:
    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is required to run LangGraph agent.")

        self.tools = get_tools()
        self.tool_node = ToolNode(self.tools)
        self.llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            temperature=0,
        ).bind_tools(self.tools)
        self.graph = self._build_graph()
        self.session_messages: dict[str, list[BaseMessage]] = {}

    def _agent_node(self, state: AgentState) -> dict[str, list[BaseMessage]]:
        system_prompt = SystemMessage(
            content=(
                "You are an AI assistant for life-sciences CRM field reps. "
                "Use tools to extract/update form fields from chat messages. "
                "Call tools in a single pass only and avoid repeated retries. "
                "Do not ask user to manually edit form. "
                "Current draft JSON: "
                f"{json.dumps(state.get('draft', {}), default=str)}"
            )
        )
        response = self.llm.invoke([system_prompt] + state["messages"])
        return {"messages": [response]}

    @staticmethod
    def _should_continue(state: AgentState) -> str:
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return END

    def _build_graph(self):
        graph = StateGraph(AgentState)
        graph.add_node("agent", self._agent_node)
        graph.add_node("tools", self.tool_node)
        graph.set_entry_point("agent")
        graph.add_conditional_edges("agent", self._should_continue)
        # End after one tool execution round to prevent unbounded tool-call loops.
        graph.add_edge("tools", END)
        return graph.compile()

    @staticmethod
    def _safe_json(content: str) -> dict[str, Any]:
        try:
            return json.loads(content)
        except Exception:
            return {"raw": content}

    @staticmethod
    def _normalize_patch_value(key: str, value: Any) -> Any:
        if isinstance(value, str):
            trimmed = value.strip()
            lowered = trimmed.lower()
            if lowered in {"null", "none", "n/a", "na", ""}:
                return None

            if key in {"attendees", "materials_shared", "samples_distributed"}:
                # Accept comma-separated strings from the LLM and normalize to list.
                parts = [part.strip() for part in trimmed.split(",") if part.strip()]
                return parts if parts else None

            return trimmed

        if key in {"attendees", "materials_shared", "samples_distributed"} and isinstance(value, list):
            normalized = [str(item).strip() for item in value if str(item).strip()]
            return normalized

        return value

    def _apply_patch(self, draft: dict[str, Any], patch: dict[str, Any]) -> None:
        for key, value in patch.items():
            value = self._normalize_patch_value(key, value)
            if value is None:
                continue
            draft[key] = value

    def _merge_tool_results(
        self, draft: dict[str, Any], messages: list[BaseMessage]
    ) -> list[dict[str, Any]]:
        tool_events: list[dict[str, Any]] = []

        for message in messages:
            if not isinstance(message, ToolMessage):
                continue

            payload = self._safe_json(str(message.content))
            name = message.name or "unknown_tool"
            tool_events.append({"tool_name": name, "payload": payload})

            if name in {"log_interaction", "edit_interaction"}:
                patch = payload.get("patch", {})
                if isinstance(patch, dict):
                    self._apply_patch(draft, patch)
            elif name == "classify_sentiment":
                sentiment = payload.get("sentiment")
                if sentiment:
                    draft["sentiment"] = sentiment
            elif name == "extract_materials_shared":
                materials = payload.get("materials_shared")
                if isinstance(materials, list):
                    draft["materials_shared"] = materials
            elif name == "suggest_follow_up":
                follow_up = payload.get("follow_up_action")
                if follow_up:
                    draft["follow_up_action"] = follow_up

        return tool_events

    def process(
        self,
        user_message: str,
        draft: dict[str, Any],
        session_id: str | None = None,
    ) -> dict[str, Any]:
        sid = session_id or str(uuid.uuid4())
        history = self.session_messages.get(sid, [])
        input_messages = history + [HumanMessage(content=user_message)]

        state: AgentState = {
            "messages": input_messages,
            "draft": draft,
        }
        result = self.graph.invoke(state, config={"recursion_limit": 3})
        messages = result["messages"]
        updated_draft = dict(draft)
        tool_events = self._merge_tool_results(updated_draft, messages)

        assistant_message = "Interaction processed."
        for message in reversed(messages):
            if isinstance(message, AIMessage) and not message.tool_calls:
                if isinstance(message.content, str):
                    assistant_message = message.content
                else:
                    assistant_message = str(message.content)
                break

        self.session_messages[sid] = [
            msg
            for msg in messages
            if isinstance(msg, (HumanMessage, AIMessage)) and not getattr(msg, "tool_calls", None)
        ][-12:]

        return {
            "session_id": sid,
            "assistant_message": assistant_message,
            "draft": updated_draft,
            "tool_events": tool_events,
        }
