"""Format card access events for the maintenance console."""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class AccessEvent:
    card_id: str
    granted: bool
    occurred_at: datetime


def format_access_event(event: AccessEvent) -> str:
    status = "granted" if event.granted else "denied"
    timestamp = event.occurred_at.astimezone(timezone.utc).isoformat()
    return f"{timestamp} card={event.card_id} access={status}"
