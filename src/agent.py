from __future__ import annotations

from dataclasses import dataclass, field

from src.escalation import detect_escalation
from src.llm_client import GroqLLM
from src.sop_loader import sop_as_context


QUALIFICATION_QUESTIONS = [
    ("service_interest", "Which service are you interested in: Botox, fillers, or a consultation?"),
    ("visited_before", "Have you visited Bloom Aesthetics Clinic before?"),
    ("booking_preference", "Would you prefer booking via WhatsApp or the website?"),
]


@dataclass
class ConversationState:
    customer_messages: list[str] = field(default_factory=list)
    assistant_messages: list[str] = field(default_factory=list)
    lead_details: dict[str, str] = field(default_factory=dict)
    pending_question_key: str | None = None
    unanswered_count: int = 0
    sop_gaps: list[str] = field(default_factory=list)
    escalation_reason: str | None = None
    customer_intent: str = "General enquiry"


class SupportAgent:
    def __init__(self, sop: dict, llm: GroqLLM | None = None) -> None:
        self.sop = sop
        self.llm = llm or GroqLLM()
        self.state = ConversationState()
        self.system_prompt = self._build_system_prompt()

    def respond(self, customer_message: str) -> str:
        self.state.customer_messages.append(customer_message)

        if customer_message.lower().strip() in {"end", "summary", "done", "quit"}:
            reply = self.generate_summary()
            self.state.assistant_messages.append(reply)
            return reply

        if self.state.escalation_reason:
            reply = (
                "A human team member should continue this conversation. "
                f"Escalation reason: {self.state.escalation_reason}."
            )
            self.state.assistant_messages.append(reply)
            return reply

        if self.state.pending_question_key:
            self.state.lead_details[self.state.pending_question_key] = customer_message
            self.state.pending_question_key = None
            reply = self._next_qualification_reply()
            self.state.assistant_messages.append(reply)
            return reply

        reason = detect_escalation(customer_message, self.state.unanswered_count)
        if reason:
            reply = self._escalate(reason)
            self.state.assistant_messages.append(reply)
            return reply

        answer = self._answer_from_sop(customer_message)
        if answer is None:
            self.state.unanswered_count += 1
            self.state.sop_gaps.append(customer_message)
            reply = self._escalate("Out-of-scope question not covered by SOP")
            self.state.assistant_messages.append(reply)
            return reply

        self.state.customer_intent = self._infer_intent(customer_message)
        reply = f"{answer}\n\n{self._next_qualification_reply()}"
        reply = self.llm.improve_reply(self.system_prompt, reply, customer_message)
        self.state.assistant_messages.append(reply)
        return reply

    def generate_summary(self) -> str:
        summary_input = self._summary_input()
        llm_summary = self.llm.generate_summary(self.system_prompt, summary_input)
        if llm_summary:
            return llm_summary
        return self._fallback_summary()

    def _answer_from_sop(self, message: str) -> str | None:
        text = message.lower()
        services = self.sop["services"]
        mentions_known_service = any(word in text for word in ["botox", "filler", "consultation"])

        if "botox" in text and any(word in text for word in ["price", "cost", "how much", "charge"]):
            return f"Botox starts from {services['Botox']}."
        if "filler" in text and any(word in text for word in ["price", "cost", "how much", "charge"]):
            return f"Fillers start from {services['Fillers']}."
        if "consultation" in text and any(word in text for word in ["price", "cost", "free", "how much"]):
            return f"Consultations are {services['Consultations']}."
        if "hour" in text or "open" in text or "timing" in text or "time" in text:
            return f"{self.sop['business_name']} is open {self.sop['hours']}."
        if "book" in text or "appointment" in text or "schedule" in text:
            return self.sop["booking"]
        if "cancel" in text or "cancellation" in text:
            return self.sop["cancellation_policy"]
        if "do you offer" in text and not mentions_known_service:
            return None
        if "service" in text or "offer" in text or "treatment" in text:
            service_list = ", ".join(f"{name} ({price})" for name, price in services.items())
            return f"The clinic offers {service_list}."

        return None

    def _next_qualification_reply(self) -> str:
        for key, question in QUALIFICATION_QUESTIONS:
            if key not in self.state.lead_details:
                self.state.pending_question_key = key
                return question
        return "Thank you. I have the key details needed to help the team follow up."

    def _escalate(self, reason: str) -> str:
        self.state.escalation_reason = reason
        return (
            "I do not want to guess or give you inaccurate information. "
            "I will hand this over to a human team member. "
            f"Escalation reason: {reason}."
        )

    def _infer_intent(self, message: str) -> str:
        text = message.lower()
        if "price" in text or "cost" in text or "how much" in text:
            return "Pricing enquiry"
        if "book" in text or "appointment" in text:
            return "Booking enquiry"
        if "hour" in text or "open" in text:
            return "Opening hours enquiry"
        return "Clinic service enquiry"

    def _summary_input(self) -> str:
        return (
            "Create a structured conversation summary using only the details below.\n\n"
            f"SOP:\n{sop_as_context(self.sop)}\n\n"
            f"Customer messages: {self.state.customer_messages}\n"
            f"Lead details: {self.state.lead_details}\n"
            f"SOP gaps: {self.state.sop_gaps}\n"
            f"Escalation reason: {self.state.escalation_reason}\n"
        )

    def _fallback_summary(self) -> str:
        lead_details = self.state.lead_details or {"status": "No lead details collected"}
        gaps = self.state.sop_gaps or ["None identified"]
        next_action = (
            "Human follow-up required"
            if self.state.escalation_reason
            else "Continue booking or follow-up through WhatsApp or website"
        )

        return (
            "Conversation Summary\n"
            f"- Customer intent: {self.state.customer_intent}\n"
            f"- Key details collected: {lead_details}\n"
            f"- SOP gaps identified: {gaps}\n"
            f"- Escalation reason: {self.state.escalation_reason or 'None'}\n"
            f"- Recommended next action: {next_action}"
        )

    def _build_system_prompt(self) -> str:
        return (
            "You are the AI customer support assistant for Bloom Aesthetics Clinic. "
            "Use only the SOP facts provided by the application. Do not invent prices, "
            "medical advice, policies, services, or booking details. If the SOP does "
            "not contain the answer, escalate to a human. Keep a polite, calm, helpful "
            "SMB customer-support tone. If asked for medical advice, complaints, price "
            "negotiation, or angry messages, hand off to a human."
        )
