import httpx
from typing import List, Dict
from llm_state import LLMState
from prompts import SYSTEM_PROMPT, MODERATION_PROMPT, REFUSAL_MESSAGE


class LLM:

    def __init__(self):
        self.url = "http://localhost:8081"
        self.state = LLMState()

    def start_session(self) -> str:
        """Start a new chat session with system prompt injected."""
        session_id = self.state.start_session()
        # Inject system prompt as first message
        self.state.add_message({"role": "system", "content": SYSTEM_PROMPT})
        return session_id

    def end_session(self):
        """End session — tokens reset to 4096, messages cleared."""
        self.state.end_session()

    async def chat_completion(self,
        messages: List[Dict[str, str]],
        max_tokens: int = None,
        temperature: float = 0.7):
        """Send messages to LLM. Auto-uses remaining tokens if max_tokens not set."""

        if max_tokens is None:
            max_tokens = self.state.get_remaining_tokens()

        # Auto-start session if none active
        if not self.state.is_session_active():
            self.start_session()

        # Check if tokens exhausted
        if not self.state.has_tokens():
            return {"error": "Session token limit reached. Start a new session."}

        self.state.add_message(messages)
        payload = {
            "messages": self.state.get_messages(),
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(self.url, json=payload)

        self.state.set_remaining_tokens(response.json()["usage"]["completion_tokens"])

        return response

    async def moderate_and_chat(self,
        user_message: str,
        temperature: float = 0.7):
        """Chat with built-in moderation. Blocks off-topic questions."""

        # Quick moderation check via the LLM itself
        mod_payload = {
            "messages": [
                {"role": "system", "content": "You are a moderation classifier. Respond with one word only."},
                {"role": "user", "content": MODERATION_PROMPT.format(user_message=user_message)}
            ],
            "max_tokens": 10,
            "temperature": 0.0
        }

        async with httpx.AsyncClient() as client:
            mod_response = await client.post(self.url, json=mod_payload)

        mod_result = mod_response.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip().upper()

        if "BLOCKED" in mod_result:
            return {"role": "assistant", "content": REFUSAL_MESSAGE, "moderated": True}

        # Passed moderation — proceed with normal chat
        messages = {"role": "user", "content": user_message}
        return await self.chat_completion(messages, temperature=temperature)