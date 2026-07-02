"""
Input guardrails 

Validates user messages before they reach LLM 
Raises GuardrailError with a user-friendly message if validation fails 

Checks: 
    1. Message length  - prevents token abuse 
    2. Empty content - rejects blank messages
    3. Blocked topics - rejects prompt injection attempts
"""

from app.config import settings
from app.constant import BLOCKED_PATTERNS


class GuardrailError(Exception):
    """Raised when input fails validation"""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)

def validate_input(message: str) -> str:
    """
    Validate and sanitize user input
    Returns the cleaned message or raises Guardrail Error
    """

    # 1. Strip and check empty 
    cleaned = message.strip()
    if not cleaned: 
        raise GuardrailError("Message cannot be empty")
    
    # 2. Check length message 
    if len(cleaned) > settings.MAX_MESSAGE_LENGTH: 
        raise GuardrailError(
            f"Message too long. Maximum {settings.MAX_MESSAGE_LENGTH} characters."
        )
    
    # 3. Check for prompt injection patterns 
    lower = cleaned.lower()
    for pattern in BLOCKED_PATTERNS: 
        if pattern in lower: 
            raise GuardrailError(
                "Your message was flagged by our content filter"
                "Please rephrase your request"
            )
        
    return cleaned