# Client Proposal Pipeline

Multi-agent proposal generation pipeline using CrewAI + LiteLLM + OpenRouter.

## Stack
- CrewAI
- LiteLLM
- Pydantic
- Typer
- Rich
- structlog

## Run
```bash
uv sync
uv run python app/main.py
uv run python -m app.main --transcript a
```

## Evals
```bash
make eval
```

# VENV activation
.venv\Scripts\Activate.ps1