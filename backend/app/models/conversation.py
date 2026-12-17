"""Conversation and message models: the core of the chat feature."""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ConversationStatus(StrEnum):
    ACTIVE = "active"
    CLOSED = "closed"


class MessageRole(StrEnum):
    USER = "user"  # The customer
    ASSISTANT = "assistant"  # The AI


def _enum_column(enum_class: type[StrEnum]) -> Enum:
    """Store enums as their lowercase *values* in a VARCHAR column.

    ``native_enum=False`` avoids Postgres ENUM types, which are awkward to
    change in migrations. Pydantic validation guarantees only valid values
    reach the database.
    """
    return Enum(
        enum_class,
        native_enum=False,
        length=20,
        values_callable=lambda members: [member.value for member in members],
    )


class Conversation(Base):
    __tablename__ = "conversations"

    # UUIDs (not 1, 2, 3 ...) so IDs cannot be guessed or enumerated.
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    status: Mapped[ConversationStatus] = mapped_column(
        _enum_column(ConversationStatus), default=ConversationStatus.ACTIVE
    )
    # SHA-256 of the customer's access token. The token itself is never stored.
    token_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        # Serves the most common query: "messages of conversation X, in time order".
        Index("ix_messages_conversation_id_created_at", "conversation_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE")
    )
    role: Mapped[MessageRole] = mapped_column(_enum_column(MessageRole))
    content: Mapped[str] = mapped_column(Text)

    # Filled in for assistant messages: which model answered, and what it cost.
    model: Mapped[str | None] = mapped_column(String(100))
    prompt_tokens: Mapped[int | None] = mapped_column(Integer)
    completion_tokens: Mapped[int | None] = mapped_column(Integer)

    # clock_timestamp() (not now()): now() is fixed for a whole transaction,
    # so two messages saved in one transaction would get identical times and
    # an unreliable order. clock_timestamp() is the real time of each INSERT.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("clock_timestamp()")
    )

    conversation: Mapped[Conversation] = relationship(back_populates="messages")
