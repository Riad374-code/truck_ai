
from abc import dataclass
from typing import List, Dict, Optional

@dataclass
class AgentState:
    messages: List[Dict[str, str]]
    tools : Optional[List[Tool]] = None

    
    
