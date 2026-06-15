# ReAct Agent

A small Python agent that uses the ReAct pattern (Reason → Act → Observe) with [OpenRouter](https://openrouter.ai/).

## Tools

- `get_summary` — search Wikipedia
- `quick_math` — evaluate math expressions
- `fetch_todo` — fetch a sample todo from JSONPlaceholder

The agent **responds only when a tool can handle the request**; otherwise it stays silent.

Tool calls use the format `Action: tool_name[input]`, e.g. `Action: quick_math[2+2]` or `Action: fetch_todo[]`.

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install httpx python-dotenv
```

Create a `.env` file in the project root:

```
OPENROUTER_API_KEY=your_key_here
```

Get an API key from [OpenRouter](https://openrouter.ai/).

## Run

```bash
python agent.py
```

Type `exit` to quit.

## Example prompts

| Prompt | Expected |
|--------|----------|
| `What is 2 + 2?` | Answer via `quick_math` |
| `What is the capital of France?` | Answer via `get_summary` |
| `Show me a todo` | Answer via `fetch_todo[]` |
| `Hello!` | No output (no matching tool) |
