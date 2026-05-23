from __future__ import annotations

from pathlib import Path

from src.agent import SupportAgent
from src.sop_loader import load_sop


ROOT = Path(__file__).resolve().parents[1]
SOP_PATH = ROOT / "sop" / "bloom_aesthetics.json"


def main() -> None:
    sop = load_sop(SOP_PATH)
    agent = SupportAgent(sop)

    print(f"AI Support Workflow: {sop['business_name']}")
    print("Type 'summary' to end the session and generate a summary.")
    print("Type 'quit' to exit.\n")

    while True:
        customer_message = input("Customer: ").strip()
        if not customer_message:
            continue

        reply = agent.respond(customer_message)
        print(f"\nAI: {reply}\n")

        if customer_message.lower() in {"summary", "done", "quit", "end"}:
            break


if __name__ == "__main__":
    main()
