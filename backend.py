import os
import json
import base64
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Union
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from fastapi.responses import StreamingResponse

load_dotenv(dotenv_path=".env")

app = FastAPI(title="OpenAI Chatbot API")

with open("config.json", 'r', encoding='utf-8') as file:
    config = json.load(file)
ALLOWED_MODELS = config["openai_models"]
DEFAULT_MODEL = config.get("default_model", ALLOWED_MODELS[0])

if DEFAULT_MODEL not in ALLOWED_MODELS:
    raise ValueError(f"default_model {DEFAULT_MODEL!r} is not in openai_models")

def resolve_model(name: str) -> str:
    return name if name in ALLOWED_MODELS else DEFAULT_MODEL

class HistoryTurn(BaseModel):
    role: str                              # "user" | "assistant"
    content: str
    image_base64: Optional[str] = None
    image_mime_type: Optional[str] = None

class ChatRequest(BaseModel):
    system: str
    message: str
    history: list[HistoryTurn] = []
    model: str
    max_tokens: int
    image_base64: Optional[str] = None   # raw base64 string, no data: prefix
    image_mime_type: Optional[str] = None  # e.g. "image/png"

class ChatResponse(BaseModel):
    reply: str

def _user_content(
    text: str,
    image_base64: Optional[str],
    image_mime_type: Optional[str],
) -> Union[str, list[dict]]:
    """Plain string when there's no image, multimodal block list when there is."""
    if not image_base64:
        return text
    data_url = f"data:{image_mime_type};base64,{image_base64}"
    return [
        {"type": "text", "text": text},
        {"type": "image_url", "image_url": {"url": data_url}},
    ]

def build_messages(request: ChatRequest) -> list:
    messages = [SystemMessage(content=request.system)]

    for turn in request.history:
        if turn.role == "user":
            messages.append(HumanMessage(
                content=_user_content(turn.content, turn.image_base64, turn.image_mime_type)
            ))
        elif turn.role == "assistant":
            messages.append(AIMessage(content=turn.content))

    messages.append(HumanMessage(
        content=_user_content(request.message, request.image_base64, request.image_mime_type)
    ))
    return messages

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    model_name = resolve_model(request.model)
    llm = ChatOpenAI(
        model=model_name,
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.7,
        max_tokens=request.max_tokens,
    )
    response = llm.invoke(build_messages(request))
    return ChatResponse(reply=response.content)


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    model_name = resolve_model(request.model)
    llm = ChatOpenAI(
        model=model_name,
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.7,
        max_tokens=request.max_tokens,
        streaming=True,
    )
    messages = build_messages(request)

    def token_generator():
        for chunk in llm.stream(messages):
            if chunk.content:
                yield chunk.content

    return StreamingResponse(token_generator(), media_type="text/plain")

@app.get("/")
def root():
    return {"status": "Chatbot API is running"}