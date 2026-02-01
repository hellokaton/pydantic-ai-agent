from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .agents import (
    Briefing,
    PersonaDeps,
    ToolDeps,
    briefing_agent,
    list_agent,
    simple_agent,
    system_agent,
    tool_agent,
)

app = FastAPI(title="FastAPI + PydanticAI Demo", version="0.1.0")


class PromptRequest(BaseModel):
    prompt: str = Field(..., examples=["用一句话解释什么是向量数据库。"])


class SystemPromptRequest(BaseModel):
    prompt: str
    persona: str | None = Field(None, examples=["资深产品经理"])
    audience: str | None = Field(None, examples=["非技术团队"])
    language: str = Field("中文", examples=["中文", "English"])


class BriefingRequest(BaseModel):
    topic: str = Field(..., examples=["RAG 在客服场景的优势"])


class ListRequest(BaseModel):
    topic: str = Field(..., examples=["多模态 Agent"])
    count: int = Field(5, ge=1, le=10)


class ToolRequest(BaseModel):
    question: str = Field(..., examples=["我们周六营业到几点？"])
    store_name: str = Field("Demo Store", examples=["Pydantic Cafe"])


DEFAULT_POLICIES = {
    "shipping": "Standard shipping takes 3-5 business days. Expedited shipping takes 1-2 business days.",
    "refund": "Refunds are accepted within 30 days with a receipt. Digital goods are non-refundable.",
    "pricing": "Bulk orders over 20 items receive a 10% discount.",
}


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "FastAPI + PydanticAI demo is running.",
        "docs": "/docs",
    }


@app.post("/agents/simple")
async def run_simple(body: PromptRequest) -> dict[str, str]:
    result = await simple_agent.run(body.prompt)
    return {"output": result.output}


@app.post("/agents/system")
async def run_system(body: SystemPromptRequest) -> dict[str, str]:
    deps = PersonaDeps(persona=body.persona, audience=body.audience, language=body.language)
    result = await system_agent.run(body.prompt, deps=deps)
    return {"output": result.output}


@app.post("/agents/briefing", response_model=Briefing)
async def run_briefing(body: BriefingRequest) -> Briefing:
    prompt = f"请用中文生成关于以下主题的简报：{body.topic}"
    result = await briefing_agent.run(prompt)
    return result.output


@app.post("/agents/list")
async def run_list(body: ListRequest) -> dict[str, list[str]]:
    prompt = f"列出 {body.count} 条关于{body.topic}的要点。"
    result = await list_agent.run(prompt)
    return {"items": result.output}


@app.post("/agents/tool")
async def run_tool(body: ToolRequest) -> dict[str, str]:
    deps = ToolDeps(store_name=body.store_name, policies=DEFAULT_POLICIES)
    prompt = f"店铺名称：{body.store_name}。用户问题：{body.question}"
    result = await tool_agent.run(prompt, deps=deps)
    return {"output": result.output}
