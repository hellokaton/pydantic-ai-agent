from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

from .config import MODEL


@dataclass(frozen=True)
class PersonaDeps:
    persona: str | None
    audience: str | None
    language: str


@dataclass(frozen=True)
class ToolDeps:
    store_name: str
    policies: dict[str, str]


class Briefing(BaseModel):
    title: str = Field(..., description="Brief title")
    summary: str = Field(..., description="2-3 sentence summary")
    bullets: list[str] = Field(..., min_length=3, max_length=5)
    follow_ups: list[str] = Field(..., min_length=1, max_length=3)


simple_agent = Agent(
    MODEL,
    name="simple",
)

system_agent = Agent(
    MODEL,
    name="system",
    deps_type=PersonaDeps,
    system_prompt=(
        "You are a concise assistant. Prefer clear structure, short sentences, "
        "and provide actionable answers."
    ),
)


@system_agent.system_prompt
def persona_prompt(ctx: RunContext[PersonaDeps]) -> str:
    if not ctx.deps.persona and not ctx.deps.audience:
        return ""
    persona = ctx.deps.persona or "helpful assistant"
    audience = ctx.deps.audience or "general audience"
    return (
        f"Adopt the persona: {persona}. Tailor the response for {audience}. "
        f"Respond in {ctx.deps.language}."
    )


briefing_agent = Agent(
    MODEL,
    name="briefing",
    output_type=Briefing,
    instructions=(
        "Generate a concise briefing with a clear title, summary, 3-5 bullets, "
        "and 1-3 follow-up questions."
    ),
)


list_agent = Agent(
    MODEL,
    name="list",
    output_type=list[str],
    instructions="Return only a list of concise bullet items.",
)


tool_agent = Agent(
    MODEL,
    name="tool",
    deps_type=ToolDeps,
    system_prompt=(
        "You are a customer support assistant. Use tools to fetch policy or "
        "store hours when needed, then answer in a friendly, concise tone."
    ),
)


@tool_agent.tool_plain
def get_store_hours(day: str) -> str:
    """Return store hours for the given day.

    Args:
        day: Day of week, e.g. Monday, Tuesday.
    """
    hours = {
        "monday": "09:00-18:00",
        "tuesday": "09:00-18:00",
        "wednesday": "09:00-18:00",
        "thursday": "09:00-18:00",
        "friday": "09:00-18:00",
        "saturday": "10:00-16:00",
        "sunday": "closed",
    }
    return hours.get(day.strip().lower(), "09:00-18:00")


@tool_agent.tool
def get_policy(ctx: RunContext[ToolDeps], policy: Literal["shipping", "refund", "pricing"]) -> str:
    """Get a policy snippet.

    Args:
        policy: Which policy to retrieve (shipping, refund, pricing).
    """
    policy_text = ctx.deps.policies.get(policy, "Policy not found.")
    return f"{ctx.deps.store_name} {policy} policy: {policy_text}"


@tool_agent.tool
def current_utc_time(ctx: RunContext[ToolDeps]) -> str:
    """Return the current UTC time for reference."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
