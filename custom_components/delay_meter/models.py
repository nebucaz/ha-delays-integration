"""Typed models for delay-meter Public API responses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True, frozen=True)
class Observation:
    """One Line, Journey, or Segment being watched by the account."""

    id: str
    name: str
    type: str
    status: str
    delay_minutes: float
    has_cancellation: bool
    aimed_departure_time: str
    created_at: str
    line_ref: str
    origin_stop_ref: str
    stop_point_ref: str
    direction_name: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Observation:
        """Build an Observation from a parsed JSON object."""
        return cls(
            id=data["id"],
            name=data["name"],
            type=data["type"],
            status=data["status"],
            delay_minutes=data["delay_minutes"],
            has_cancellation=data["has_cancellation"],
            aimed_departure_time=data["aimed_departure_time"],
            created_at=data["created_at"],
            line_ref=data["line_ref"],
            origin_stop_ref=data["origin_stop_ref"],
            stop_point_ref=data["stop_point_ref"],
            direction_name=data["direction_name"],
        )
