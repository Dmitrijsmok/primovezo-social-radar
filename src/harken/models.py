"""Core data models for Harken.

Everything flowing through the pipeline is normalised into a :class:`Mention`.
Sources produce them, analyzers annotate them, the store persists them, and the
web dashboard renders them.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class Sentiment(str, Enum):
    """Coarse sentiment label. Kept deliberately small — useful, not precise."""

    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class ConversationPost(BaseModel):
    """One post in a source conversation tree attached to a matched mention."""

    id: str
    author: str | None = None
    text: str = ""
    url: str | None = None
    created_at: datetime
    reply_to_id: str | None = None
    depth: int = 0
    matched: bool = False

    @field_validator("created_at")
    @classmethod
    def _ensure_tz_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class Mention(BaseModel):
    """A single thing someone said, somewhere, that matched a tracked query.

    ``id`` is a stable content hash so the same item fetched twice (or by two
    overlapping queries) de-duplicates cleanly in the store.
    """

    id: str = ""
    source: str  # e.g. "hackernews", "reddit", "mastodon"
    query: str  # the tracked term this mention matched
    author: str | None = None
    title: str | None = None
    text: str = ""
    url: str | None = None
    created_at: datetime
    score: int | None = None  # upvotes / points / favourites, source-dependent

    # Populated by analyzers (None until analysed).
    sentiment: Sentiment | None = None
    sentiment_score: float | None = None  # signed, roughly [-1, 1]
    theme: str | None = None

    # Optional Primovezo lead-radar enrichment. These fields are persisted in
    # a separate table so upstream Harken's mention schema stays easy to sync.
    lead_relevant: bool | None = None
    lead_score: int | None = None
    lead_category: str | None = None
    lead_reason: str | None = None
    suggested_reply: str | None = None

    # Optional source conversation context. For Threads this lets a keyword
    # hit on a reply be represented by its root post plus the reply tree.
    conversation: list[ConversationPost] = Field(default_factory=list)

    @field_validator("created_at")
    @classmethod
    def _ensure_tz_aware(cls, value: datetime) -> datetime:
        """Treat a tz-naive source timestamp as UTC.

        Some source APIs (or non-conformant federated servers) return
        offset-less timestamps. Left naive, they later blow up when compared
        against an aware ``datetime`` (alert bucketing) or get silently shifted
        by the host's local offset when normalised for cursor bounds. Anchoring
        them to UTC here keeps every ``created_at`` aware and comparable.
        """
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value

    def model_post_init(self, __context) -> None:  # noqa: D401
        if not self.id:
            self.id = self.compute_id()

    @property
    def content(self) -> str:
        """Title + body, the text analyzers actually read."""
        parts = [p for p in (self.title, self.text) if p]
        return "\n".join(parts).strip()

    @property
    def latest_activity(self) -> datetime:
        """When the post or the newest reply in its conversation was written."""
        times = [self.created_at, *(item.created_at for item in self.conversation)]
        return max(_as_utc(value) for value in times)

    def compute_id(self) -> str:
        basis = self.url or f"{self.source}:{self.author}:{self.content[:200]}"
        return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:16]


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
