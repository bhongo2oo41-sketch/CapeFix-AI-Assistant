"""Unit tests for prompt construction."""

from app.ai.prompts import SYSTEM_PROMPT, build_chat_messages
from app.models import Message, MessageRole


def test_prompt_starts_with_system_prompt_then_history_in_order():
    history = [
        Message(role=MessageRole.USER, content="My tap is leaking"),
        Message(role=MessageRole.ASSISTANT, content="Sorry to hear that! Which tap?"),
    ]

    prompt = build_chat_messages(history)

    assert [(m.role, m.content) for m in prompt] == [
        ("system", SYSTEM_PROMPT),
        ("user", "My tap is leaking"),
        ("assistant", "Sorry to hear that! Which tap?"),
    ]


def test_system_prompt_contains_key_safety_rules():
    assert "Never invent prices" in SYSTEM_PROMPT
    assert "Never ask for ID numbers, banking details or passwords" in SYSTEM_PROMPT
