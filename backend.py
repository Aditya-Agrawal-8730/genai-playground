import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from fastapi.responses import StreamingResponse

load_dotenv(dotenv_path=".env")

app = FastAPI(title="OpenAI Chatbot API")

with open("config.json", 'r', encoding='utf-8') as file:
    config = json.load(file)
ALLOWED_MODELS = config["openai_models"]

class ChatRequest(BaseModel):
    system: str
    message: str
    history: list[dict] = []  # [{"role": "user"/"assistant", "content": "..."}]
    model: str
    max_tokens: int

class ChatResponse(BaseModel):
    reply: str

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    model_name = request.model if request.model in ALLOWED_MODELS else "gpt-5.4-mini"

    llm = ChatOpenAI(
        model=model_name,
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.7,
        max_tokens=request.max_tokens,
    )

    messages = [SystemMessage(content=request.system)]

    for turn in request.history:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        elif turn["role"] == "assistant":
            messages.append(AIMessage(content=turn["content"]))

    messages.append(HumanMessage(content=request.message))

    response = llm.invoke(messages)

    return ChatResponse(reply=response.content)

@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    model_name = request.model if request.model in ALLOWED_MODELS else "gpt-5.4-mini"

    llm = ChatOpenAI(
        model=model_name,
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.7,
        max_tokens=request.max_tokens,
        streaming=True,
    )

    messages = [SystemMessage(content=request.system)]
    for turn in request.history:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        elif turn["role"] == "assistant":
            messages.append(AIMessage(content=turn["content"]))
    messages.append(HumanMessage(content=request.message))

    def token_generator():
        for chunk in llm.stream(messages):
            if chunk.content:
                yield chunk.content

    return StreamingResponse(token_generator(), media_type="text/plain")

@app.get("/")
def root():
    return {"status": "Chatbot API is running"}