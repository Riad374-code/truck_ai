import uuid
from typing import List, Dict, Optional


class LLMState:
    def __init__(self):
        self.messages: List[Dict[str, str]] = []
        self.tools: Optional[List[Tool]] = None
        self.tokens: int = 4096
        self.maxtokens: int = 4096
        
        # Session tracking
        self.session_id: Optional[str] = None
        self.session_active: bool = False
    def add_message(self, message: Dict[str, str]):
        self.messages.append(message)

    def add_tool(self, tool: Tool):
        self.tools.append(tool)

    def get_messages(self) -> List[Dict[str, str]]:
        return self.messages

    def get_tools(self) -> Optional[List[Tool]]:
        return self.tools

    def clear_messages(self):
        self.messages = []

    def clear_tools(self):
        self.tools = None

    def clear(self):
        self.messages = []
        self.tools = None
    
    def set_remaining_tokens(self, tokens):
        if self.tokens > 0 and self.maxtokens - tokens > 0:
            self.tokens = self.maxtokens - tokens
        else:
            self.tokens = 0

    def get_remaining_tokens(self):
        return self.tokens

    # ── Session management ──────────────────────────
    def start_session(self) -> str:
        """Start a new session. Resets tokens and messages."""
        self.session_id = str(uuid.uuid4())
        self.session_active = True
        self.tokens = self.maxtokens
        self.messages = []
        return self.session_id

    def end_session(self):
        """End current session. Resets tokens back to max."""
        self.session_active = False
        self.tokens = self.maxtokens
        self.messages = []
        self.session_id = None

    def is_session_active(self) -> bool:
        return self.session_active

    def get_session_id(self) -> Optional[str]:
        return self.session_id

    def has_tokens(self) -> bool:
        """Check if session still has tokens left."""
        return self.tokens > 0

    def __str__(self) -> str:
        return (
            f"LLMState(session={self.session_id or 'none'}, "
            f"active={self.session_active}, "
            f"tokens={self.tokens}/{self.maxtokens}, "
            f"messages={len(self.messages)}, "
            f"tools={len(self.tools) if self.tools else 0})"
        )