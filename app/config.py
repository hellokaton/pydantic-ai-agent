from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()


@dataclass(frozen=True)
class Settings:
    model: str
    base_url: str | None
    api_key: str | None


def load_settings() -> Settings:
    return Settings(
        model=os.getenv("LLM_MODEL", "claude-3-7-sonnet"),
        base_url=os.getenv("LLM_BASE_URL"),
        api_key=os.getenv("LLM_API_KEY"),
    )


def build_model(settings: Settings) -> OpenAIChatModel:
    provider = OpenAIProvider(
        base_url=settings.base_url,
        api_key=settings.api_key,
    )
    return OpenAIChatModel(settings.model, provider=provider)


SETTINGS = load_settings()
MODEL = build_model(SETTINGS)
