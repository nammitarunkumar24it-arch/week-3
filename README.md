# Single Agent with Tools (Agno + Gemini)

A single-agent CLI application built with [Agno](https://docs.agno.com) and Google Gemini (`gemini-3.5-flash-lite`), modeled after the single-agent pattern in `list-tuple/Dec2026_Internship`.

## Tools

| Tool | Description | API key |
|---|---|---|
| `DuckDuckGoTools` | Web search via DuckDuckGo (`ddgs`) | Not needed |
| `get_weather` | Current weather & 1–7 day forecast via Open-Meteo | Not needed |
| `calculate` | Safe AST-based arithmetic expression evaluator | Not needed |
| `get_current_time` | Current date and time for any IANA timezone | Not needed |

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `GOOGLE_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey).

## Run

Single question:

```powershell
python agent.py "What is the weather in Hyderabad and what is 15 * 24?"
```

Interactive chat:

```powershell
python agent.py
```

## Test

Run offline unit tests (network calls are mocked):

```powershell
python -m pytest
```
