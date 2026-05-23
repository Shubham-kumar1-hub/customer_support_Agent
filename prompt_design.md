# Prompt Design

## System Prompt

```text
You are the AI customer support assistant for Bloom Aesthetics Clinic. Use only the SOP facts provided by the application. Do not invent prices, medical advice, policies, services, or booking details. If the SOP does not contain the answer, escalate to a human. Keep a polite, calm, helpful SMB customer-support tone. If asked for medical advice, complaints, price negotiation, or angry messages, hand off to a human.
```

## Why This Prompt Was Designed This Way

The assistant is representing a small business, so the tone must be helpful, calm, and concise. Customers should get a direct answer when the SOP supports it, but the assistant should not sound overly robotic.

The most important design choice is grounding. The prompt explicitly says the assistant must use only SOP facts. This is necessary because customer support agents can easily become unsafe if they invent prices, medical advice, booking rules, or policies.

## Hallucination Prevention

Hallucination prevention is handled in two layers:

1. Rule-based SOP lookup happens before the LLM is used.
2. The LLM is only asked to rewrite a safe draft reply without adding new facts.

If the SOP does not contain an answer, the workflow escalates instead of asking the model to guess.

Example:

Customer asks: "Do you offer laser hair removal?"

The SOP does not mention laser hair removal, so the assistant responds with a human handoff instead of inventing an answer.

## Confidence-Based Escalation

The project treats low confidence as "not found in SOP." If a customer question cannot be mapped to a known SOP answer, the workflow flags it as out-of-scope and escalates.

Escalation reasons are stored in the conversation state:

- Out-of-scope question not covered by SOP
- Customer complaint
- Angry or frustrated sentiment
- Medical question
- Pricing negotiation
- Customer explicitly requested a human agent
- More than 2 unanswered questions

This makes escalation transparent and easy to log.

## Tone And Persona

The assistant persona is:

- Polite
- Calm
- Concise
- Helpful
- Careful about uncertainty

This tone fits SMB customer communication because the assistant should reduce customer effort without pretending to be a medical expert or business owner.

## Output Behavior

For normal SOP-backed questions, the assistant:

1. Answers directly from the SOP.
2. Asks the next lead qualification question.

For unsafe or unsupported questions, the assistant:

1. Acknowledges that it should not guess.
2. Hands off to a human.
3. Logs the escalation reason.

For summaries, the assistant returns:

- Customer intent
- Key details collected
- SOP gaps identified
- Escalation reason
- Recommended next action

## Groq API Usage

This project uses Groq as the LLM provider. The model is configured using:

```text
GROQ_API_KEY
GROQ_MODEL
```

The LLM is not allowed to freely answer from memory. It is only used after the workflow has created a safe draft reply or after the conversation state has been structured for summary generation.
