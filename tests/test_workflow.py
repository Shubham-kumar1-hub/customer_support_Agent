from src.agent import SupportAgent
from src.sop_loader import load_sop


class DummyLLM:
    def improve_reply(self, system_prompt: str, draft_reply: str, customer_message: str) -> str:
        return draft_reply

    def generate_summary(self, system_prompt: str, summary_input: str) -> None:
        return None


def make_agent() -> SupportAgent:
    return SupportAgent(load_sop("sop/bloom_aesthetics.json"), llm=DummyLLM())


def test_in_sop_botox_price_answer() -> None:
    agent = make_agent()
    reply = agent.respond("What are your Botox prices?")
    assert "GBP 200" in reply


def test_out_of_scope_question_escalates() -> None:
    agent = make_agent()
    reply = agent.respond("Do you offer laser hair removal?")
    assert "human" in reply.lower()
    assert "Out-of-scope" in reply


def test_complaint_escalates() -> None:
    agent = make_agent()
    reply = agent.respond("I am angry and want to complain about bad service.")
    assert "human" in reply.lower()
    assert agent.state.escalation_reason is not None


def test_lead_qualification_collects_answers() -> None:
    agent = make_agent()
    agent.respond("What are your Botox prices?")
    agent.respond("Botox")
    agent.respond("No")
    agent.respond("WhatsApp")
    assert agent.state.lead_details["service_interest"] == "Botox"
    assert agent.state.lead_details["visited_before"] == "No"
    assert agent.state.lead_details["booking_preference"] == "WhatsApp"
