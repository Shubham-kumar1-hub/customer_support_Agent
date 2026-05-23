from __future__ import annotations


ANGRY_WORDS = {
    "angry",
    "annoyed",
    "frustrated",
    "upset",
    "ridiculous",
    "terrible",
    "bad service",
    "unhappy",
}

COMPLAINT_WORDS = {"complaint", "complain", "refund", "charged me", "wrong", "issue"}

MEDICAL_WORDS = {
    "safe",
    "side effect",
    "side effects",
    "pregnant",
    "allergy",
    "allergic",
    "infection",
    "medicine",
    "medical",
    "doctor",
    "diagnose",
}

NEGOTIATION_WORDS = {
    "discount",
    "cheaper",
    "negotiate",
    "lower price",
    "best price",
    "price match",
}

HUMAN_REQUEST_WORDS = {
    "human",
    "agent",
    "manager",
    "representative",
    "call me",
    "talk to someone",
    "speak to someone",
}


def detect_escalation(message: str, unanswered_count: int = 0) -> str | None:
    """Return an escalation reason when a customer message needs human handoff."""
    text = message.lower()

    if unanswered_count > 2:
        return "More than 2 unanswered questions"
    if any(word in text for word in HUMAN_REQUEST_WORDS):
        return "Customer explicitly requested a human agent"
    if any(word in text for word in COMPLAINT_WORDS):
        return "Customer complaint"
    if any(word in text for word in ANGRY_WORDS):
        return "Angry or frustrated sentiment"
    if any(word in text for word in MEDICAL_WORDS):
        return "Medical question"
    if any(word in text for word in NEGOTIATION_WORDS):
        return "Pricing negotiation"

    return None
