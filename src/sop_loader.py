from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_sop(path: str | Path) -> dict[str, Any]:
    """Load the SOP JSON file used to ground all support answers."""
    sop_path = Path(path)
    with sop_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def sop_as_context(sop: dict[str, Any]) -> str:
    services = ", ".join(f"{name}: {price}" for name, price in sop["services"].items())
    rules = ", ".join(sop["escalation_rules"])
    return (
        f"Business: {sop['business_name']}\n"
        f"Hours: {sop['hours']}\n"
        f"Services: {services}\n"
        f"Booking: {sop['booking']}\n"
        f"Cancellation policy: {sop['cancellation_policy']}\n"
        f"Escalation rules: {rules}"
    )
