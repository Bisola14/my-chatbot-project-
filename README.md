# AI-Powered Customer Support Chatbot

A user-centred customer-support prototype originally developed for my 2024 bachelor's thesis at Centria University of Applied Sciences, Finland. Updated in December 2026 to improve the web interface, response routing, resilience and testing.

The example business is AF Beauty Castle. Business details and policies are illustrative; the app is not connected to live orders, bookings or human agents.

## Features

- Responsive browser chat with quick questions, message history during the page session and a reset action.
- Deterministic FAQ routing with natural question variations and a simple browser-session follow-up.
- Optional local Qwen 2.5 generation through Ollama; predictable fallback when the model is disabled or unavailable.
- Separate JSON API for the browser and XML response endpoint for experimental Twilio WhatsApp integration.
- Input validation, escaped XML, safe text rendering and automated tests.

## Technology

Python · Flask · HTML · CSS · JavaScript · Ollama / Qwen 2.5 · Twilio-compatible webhook

## Architecture

```mermaid
flowchart LR
    Web[Browser chat] --> API[Flask JSON API]
    WA[WhatsApp sandbox] --> XML[Flask XML endpoint]
    API --> Router[Shared reply logic]
    XML --> Router
    Router --> FAQ[FAQ catalogue]
    Router --> AI[Optional Ollama model]
    Router --> Fallback[Fallback reply]
```

## Run locally

Requires Python 3.10 or newer. The FAQ demo works without an AI model.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://localhost:5000. On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

### Optional AI mode

Install Ollama, make sure the service is running, and download the model. Then start the app:

```bash
ollama pull qwen2.5
ENABLE_OLLAMA=1 python app.py
```

On PowerShell set `$env:ENABLE_OLLAMA="1"` before running Python. The model name can be changed with `OLLAMA_MODEL`. Set a persistent, randomly generated `SECRET_KEY` in your environment for stable sessions. Never commit secrets.

### API example

```bash
curl -X POST http://localhost:5000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"How long does delivery take?"}'
```

The response includes a reply and source (FAQ, AI or Fallback). GET `/health` checks app availability; POST `/api/reset` clears browser context.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover FAQ matching, follow-ups, fallback, simulated model timeout and Flask routes. They do not require a running Ollama model.

## Project limitations

This is a portfolio/research prototype, not production support software. The optional model can generate incorrect answers. The WhatsApp endpoint returns TwiML-compatible XML but does not verify Twilio signatures or persist per-sender conversation state. Before a public production deployment, add webhook authentication, rate limits, secure deployment configuration and a verified business knowledge base. Do not submit sensitive information.

## Thesis

[Designing a Simple AI-Powered Chatbot for Customer Support: A User-Centric Approach](https://urn.fi/URN:NBN:fi:amk-2024121034439) (2024).

**Author:** Arafat Bisola Adigun
