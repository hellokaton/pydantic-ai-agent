# FastAPI + PydanticAI Demo (Claude 3.7)

一个最小可运行的 FastAPI + PydanticAI 演示工程，包含：
- 最简单的 Agent
- 带系统提示词和动态 persona 的 Agent
- 结构化输出（Pydantic 模型）
- 列表型输出（list[str]）
- 工具调用（tool + deps）

## 1) 初始化依赖

```bash
uv sync
```

## 2) 配置模型

复制并修改 `.env.example`：

```bash
cp .env.example .env
```

示例：

```env
LLM_BASE_URL=https://your-base-url/v1
LLM_API_KEY=your-api-key
LLM_MODEL=claude-3-7-sonnet
```

> 说明：项目使用 OpenAI-compatible 接口方式配置 `base_url` 与 `api_key`。

## 3) 启动服务

```bash
uv run uvicorn app.main:app --reload
```

打开接口文档：`http://127.0.0.1:8000/docs`

## 4) 例子

### 4.1 最简单 Agent

```bash
curl -X POST http://127.0.0.1:8000/agents/simple \
  -H "Content-Type: application/json" \
  -d '{"prompt": "用一句话解释什么是向量数据库。"}'
```

### 4.2 系统提示词 + persona

```bash
curl -X POST http://127.0.0.1:8000/agents/system \
  -H "Content-Type: application/json" \
  -d '{"prompt": "给我 3 条建议。", "persona": "资深产品经理", "audience": "非技术团队", "language": "中文"}'
```

### 4.3 结构化输出

```bash
curl -X POST http://127.0.0.1:8000/agents/briefing \
  -H "Content-Type: application/json" \
  -d '{"topic": "RAG 在客服场景的优势"}'
```

### 4.4 列表输出

```bash
curl -X POST http://127.0.0.1:8000/agents/list \
  -H "Content-Type: application/json" \
  -d '{"topic": "多模态 Agent", "count": 5}'
```

### 4.5 工具调用

```bash
curl -X POST http://127.0.0.1:8000/agents/tool \
  -H "Content-Type: application/json" \
  -d '{"question": "我们周六营业到几点？", "store_name": "Pydantic Cafe"}'
```

## 目录结构

```
app/
  agents.py    # Agent 定义（system prompt / typed output / tools）
  config.py    # 模型配置（base_url / api_key / model）
  main.py      # FastAPI 路由
```
