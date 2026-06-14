import uuid
from typing import Dict, List

class ContextManager:
    def __init__(self):
        # Maps session_id to a list of messages (history)
        self.sessions: Dict[str, List[dict]] = {}
        # Max number of messages to keep in history
        self.max_history = 10

    def get_session(self, session_id: str = None) -> str:
        """Get existing session or create a new one."""
        if not session_id or session_id not in self.sessions:
            session_id = str(uuid.uuid4())
            self.sessions[session_id] = []
        return session_id

    def add_message(self, session_id: str, role: str, content: str):
        """Add a message to the session history."""
        # Ensure session exists without creating a new one
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        self.sessions[session_id].append({
            "role": role,
            "content": content
        })
        
        # Keep history within limit
        if len(self.sessions[session_id]) > self.max_history:
            # Always keep pairs of (user, assistant)
            self.sessions[session_id] = self.sessions[session_id][-self.max_history:]

    def get_history(self, session_id: str) -> List[dict]:
        """Get conversation history for a session."""
        if session_id in self.sessions:
            return self.sessions[session_id]
        return []

    def clear_session(self, session_id: str):
        """Clear conversation history for a session."""
        if session_id in self.sessions:
            self.sessions[session_id] = []

    def get_last_topic(self, session_id: str) -> str:
        """Extract the last mentioned topic/entity for follow-up resolution."""
        history = self.get_history(session_id)
        if not history:
            return ""
        
        # Look at the last few messages to infer context
        # A simple implementation just returns the last user query and assistant response
        recent = history[-2:] if len(history) >= 2 else history
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])

# Global instance
context_manager = ContextManager()
