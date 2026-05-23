# AI Customer Support Workflow

This project is a simple prototype for the Closira AI Agent Development Assignment.

It demonstrates an AI powered customer support workflow for a fictional SMB, Bloom Aesthetics Clinic. The assistant answers FAQ questions from a fixed SOP, qualifies leads, detects escalation cases, and generates a final structured conversation summary.

## What It Does

- Answers customer questions using only the SOP in `sop/bloom_aesthetics.json`
- Refuses to guess when the SOP does not contain the answer
- Asks 3 lead qualification questions
- Escalates complaints, medical questions, pricing negotiation, angry messages, explicit human requests, and out-of-scope questions
- Generates a final summary at the end of the session

## Tech Stack

- Python 3.12.7
- Groq API
- `groq` Python SDK
- `python-dotenv` for environment variables
- `pytest` for simple workflow tests

This project uses Groq because it is fast, simple to integrate, and easier to run when other paid API credits are unavailable. The LLM provider code is isolated in `src/llm_client.py`, so the rest of the workflow stays clean and easy to understand.

## Project Structure

```text
.
|-- README.md
|-- prompt_design.md
|-- pytest.ini
|-- requirements.txt
|-- run.py
|-- .env.example
|-- sop/
|   `-- bloom_aesthetics.json
|-- src/
|   |-- agent.py
|   |-- escalation.py
|   |-- llm_client.py
|   |-- main.py
|   `-- sop_loader.py
|-- tests/
|   `-- test_workflow.py
`-- test_transcripts/
    |-- 01_in_sop_question.md
    |-- 02_out_of_scope_question.md
    |-- 03_escalation_trigger.md
    |-- 04_lead_qualification.md
    `-- 05_conversation_summary.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```bash
copy .env.example .env
```

Then add your Groq key:

```text
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

## How To Run

```bash
python run.py
```

Example:

```text
Customer: What are your Botox prices?
AI: Botox starts from GBP 200.

Which service are you interested in: Botox, fillers, or a consultation?
```

Type `summary`, `done`, `end`, or `quit` to finish the session and generate a summary.

## Running Tests

```bash
pytest
```

Expected result:

```text
4 passed
```

The tests use a dummy LLM object, so they check the workflow logic without calling the Groq API.

`pytest.ini` adds the project root to the Python path, which lets the tests import modules from the `src/` folder.

## SOP Data

The assistant operates only on this SOP:

- Business: Bloom Aesthetics Clinic
- Hours: Monday to Saturday, 9 am to 7 pm
- Services:
  - Botox from GBP 200
  - Fillers from GBP 250
  - Consultations free
- Booking: WhatsApp or website
- Cancellation: 24 hours notice required
- Escalate if: complaint, medical question, pricing negotiation, or more than 2 unanswered questions

## Trade-Offs And Limitations

- The FAQ matching is intentionally simple and rule based to prevent hallucination.
- The LLM is used to polish safe draft replies and generate summaries when a Groq API key is configured.
- This is a CLI prototype, not a production chat system.
- There is no database. Conversation state is stored in memory for one session.
- Escalation detection uses keyword rules, which are easy to inspect but not as flexible as a trained classifier.

