"""FastAPI backend serving the chat UI and a chat API for the refund agent."""
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langchain.messages import AIMessage, HumanMessage
from pydantic import BaseModel, Field

from agent.agent import agent as graph, ask_agent

STATIC_DIR = Path(__file__).parent / "static"
GREETING = "I am Assistant who can help you with your refunds. How can I help you today?"

app = FastAPI(title="Refund Agent Chat")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    conversation: bool


@app.post("/api/session", response_model=ChatResponse)
def start_session() -> ChatResponse:
    """Create a chat session where the agent greets the customer first.

    The greeting is written into the agent's history so the model sees it as
    something it already said. No model call is made here.
    """
    session_id = str(uuid4())
    config = {"configurable": {"thread_id": session_id}}
    graph.update_state(config, {"messages": [AIMessage(content=GREETING)]})
    return ChatResponse(session_id=session_id, reply=GREETING, conversation=True)


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message must not be empty")

    # The session id doubles as the LangGraph thread_id, so history is kept per chat.
    session_id = req.session_id or str(uuid4())
    config = {"configurable": {"thread_id": session_id}}
    try:
        answer = ask_agent(HumanMessage(content=message), config)
    except Exception as exc:  # surface model/provider errors to the UI
        raise HTTPException(status_code=502, detail=f"Agent error: {exc}") from exc

    return ChatResponse(
        session_id=session_id,
        reply=answer.answer,
        conversation=answer.conversation,
    )


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
