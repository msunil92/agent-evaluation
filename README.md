# Agent Evaluation

A customer-support **refund agent** built with [LangChain](https://python.langchain.com/), [LangGraph](https://langchain-ai.github.io/langgraph/) and [Groq](https://groq.com/). The project is a test bed for building and evaluating tool-using agents.

## Project Information

The agent talks to a customer in a loop and decides whether a refund can be issued. It follows these rules, defined in `src/agent/prompts.py`:

- No refund for purchases older than 90 days, and no purchase can be dated in the future.
- It identifies the customer first, then retrieves their order history.
- It refunds only the items the customer asks for, and only items they actually purchased.
- If no purchase history exists, it tells the user the username is not valid and asks for another.
- It ends with either a "refund ticket issued (amount)" or a "not eligible because ..." message.

**Tools available to the agent** (`src/agent/tools.py`):

| Tool | Purpose |
| --- | --- |
| `get_user_purchase_history` | Look up a user's purchases in the mock data |
| `calculate_right_refund` | Sum the price of the items to be refunded |
| `issue_refund_ticket` | Issue a refund ticket for a user and amount |
| `check_current_date` | Return today's date, used for the 90-day rule |

**How it works**

1. `agent.py` creates the agent with `create_agent`, using an in-memory checkpointer so each conversation keeps its history (one `thread_id` per run).
2. The agent replies in plain text.
3. A second, tool-free LLM call converts each reply into the `Answer` schema (`answer`, `conversation`). `conversation` is `False` once the agent has reached a refund decision, which ends the loop.

Purchase data is mock data in `src/agent/data.py` (customers `Aarav` to `Sneha`).

## Tech Stack

- Python 3.10+
- `langchain`, `langgraph`, `langchain-groq`
- `pydantic`, `python-dotenv`
- `pytest` (development)

## Folder Structure

```
agent-evaluation/
├── src/
│   └── agent/
│       ├── __init__.py
│       ├── __main__.py      # Entry point (python -m agent)
│       ├── agent.py         # Agent creation and conversation loop
│       ├── model.py         # Chat model initialisation (Groq)
│       ├── prompts.py       # System prompt
│       ├── schemas.py       # Pydantic models (Answer, PurchaseItem)
│       ├── tools.py         # Agent tools
│       └── data.py          # Mock purchase data
│   └── app/
│       ├── __init__.py
│       ├── __main__.py      # Entry point (python -m app)
│       ├── server.py        # FastAPI app (chat API + serves UI)
│       └── static/          # index.html, style.css, chat.js
├── tests/
│   └── test_tools.py        # Unit tests for the tools
├── docs/                    # Project documentation
├── scripts/                 # Helper and evaluation scripts
├── .env.example             # Template for environment variables
├── .gitignore
├── pyproject.toml           # Package metadata and pytest config
├── requirements.txt         # Runtime dependencies
├── requirements-dev.txt     # Runtime + development dependencies
└── README.md
```

## Setup

### Prerequisites

- Python 3.10 or newer
- A [Groq API key](https://console.groq.com/keys)

### Steps

1. **Create and activate a virtual environment**
   ```bash
    python3 -m venv .venv
    source .venv/bin/activate
   ```
2. **Install dependencies** (installs the package in editable mode)
   ```bash
    pip install -r requirements-dev.txt
    pip install -e .
   ```
3. **Configure environment variables**
   ```bash
    cp .env.example .env
   ```

    Then edit `.env`:
    | Variable | Description |
    | --- | --- |
    | `GROQ_API_KEY` | Your Groq API key |
    | `MODEL_PROVIDER` | Model provider (`groq`) |
    | `MODEL` | Groq model name to use |

    Never commit `.env`; it is listed in `.gitignore`.

## Usage

Run the interactive refund conversation:

```bash
python -m agent
```

The agent starts with "I would like to request a refund" and asks you follow-up questions (for example your username and the item to return). Reply at the `reply:` prompt. The run finishes when the agent reaches a decision.

Try a valid customer such as `Aarav` (items: `book`, `pen`), or an unknown username to see the invalid-user flow.

### Chat UI

A browser chat UI for the agent lives in `src/app/` (FastAPI backend + static HTML/JS frontend):

```bash
python -m app
```

Then open http://127.0.0.1:8000. The agent greets you first with "How can I help you today?". The greeting is written into the agent's history without a model call, so the agent knows it has already said it. Each browser chat gets its own `session_id` (used as the LangGraph `thread_id`). Once the agent reaches a decision the input is disabled; click **New chat** to start over.

API:
- `POST /api/session` starts a chat and returns `{"session_id", "reply", "conversation"}` with the greeting.
- `POST /api/chat` with `{"message": "...", "session_id": "<id>"}` returns `{"session_id", "reply", "conversation"}`.

## Testing

```bash
pytest
```

The tests cover the tools only and make no LLM calls.

## Notes

- `urllib3<2` is pinned because the macOS system Python links LibreSSL, which urllib3 2.x does not support.
- Order dates in `data.py` are relative to the mock "current" date, so refund eligibility changes as time passes.
