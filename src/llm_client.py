from __future__ import annotations

import os

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv() -> bool:
        return False


class GroqLLM:
    """Tiny wrapper around the Groq API."""

    def __init__(self) -> None:
        load_dotenv()
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.enabled = bool(self.api_key)
        self._client = None

    def _get_client(self):
        if not self.enabled:
            return None
        if self._client is None:
            from groq import Groq

            self._client = Groq(
                api_key=self.api_key,
            )
        return self._client

    def improve_reply(self, system_prompt: str, draft_reply: str, customer_message: str) -> str:
        """Use Groq to polish a safe draft without changing facts."""
        client = self._get_client()
        if client is None:
            return draft_reply

        response = client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        "Customer message:\n"
                        f"{customer_message}\n\n"
                        "Safe draft reply:\n"
                        f"{draft_reply}\n\n"
                        "Rewrite the draft to sound natural and concise. "
                        "Do not add facts that are not in the draft."
                    ),
                },
            ],
        )
        return response.choices[0].message.content.strip()

    def generate_summary(self, system_prompt: str, summary_input: str) -> str | None:
        """Generate a final structured summary with Groq when an API key is available."""
        client = self._get_client()
        if client is None:
            return None

        response = client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": summary_input},
            ],
        )
        return response.choices[0].message.content.strip()
