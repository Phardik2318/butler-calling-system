"""Data models for the Butler Calling System."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .const import REQUEST_STATE_PENDING


@dataclass
class Room:
    """Represents a guest room."""
    room_number: str
    room_name: str
    room_type: str = "bedroom"
    active_request_id: Optional[str] = None

    @property
    def is_available(self) -> bool:
        return self.active_request_id is None

    def to_dict(self) -> dict:
        return {
            "room_number": self.room_number,
            "room_name": self.room_name,
            "room_type": self.room_type,
            "active_request_id": self.active_request_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Room":
        return cls(
            room_number=data["room_number"],
            room_name=data["room_name"],
            room_type=data.get("room_type", "bedroom"),
            active_request_id=data.get("active_request_id"),
        )


@dataclass
class Staff:
    """Represents a staff member (butler)."""
    staff_id: str
    staff_name: str
    device_id: str
    role: str = "butler"
    is_available: bool = True
    current_request_id: Optional[str] = None

    @property
    def notify_service(self) -> str:
        """Returns the HA notify service name for this staff member."""
        return f"notify.mobile_app_{self.device_id}"

    def to_dict(self) -> dict:
        return {
            "staff_id": self.staff_id,
            "staff_name": self.staff_name,
            "device_id": self.device_id,
            "role": self.role,
            "is_available": self.is_available,
            "current_request_id": self.current_request_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Staff":
        return cls(
            staff_id=data["staff_id"],
            staff_name=data["staff_name"],
            device_id=data["device_id"],
            role=data.get("role", "butler"),
            is_available=data.get("is_available", True),
            current_request_id=data.get("current_request_id"),
        )


@dataclass
class ServiceRequest:
    """Represents a guest service request."""
    room_number: str
    room_name: str
    service_type: str
    request_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8].upper())
    state: str = REQUEST_STATE_PENDING
    assigned_staff_id: Optional[str] = None
    assigned_staff_name: Optional[str] = None
    declined_by: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    accepted_at: Optional[datetime] = None
    arrived_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None

    @property
    def is_emergency(self) -> bool:
        from .const import SERVICE_EMERGENCY
        return self.service_type == SERVICE_EMERGENCY

    @property
    def elapsed_seconds(self) -> float:
        end = self.completed_at or self.cancelled_at or datetime.now()
        return (end - self.created_at).total_seconds()

    @property
    def elapsed_minutes(self) -> float:
        return self.elapsed_seconds / 60

    @property
    def response_seconds(self) -> Optional[float]:
        """Time from creation to acceptance."""
        if self.accepted_at:
            return (self.accepted_at - self.created_at).total_seconds()
        return None

    def to_dict(self) -> dict:
        return {
            "request_id": self.request_id,
            "room_number": self.room_number,
            "room_name": self.room_name,
            "service_type": self.service_type,
            "state": self.state,
            "assigned_staff_id": self.assigned_staff_id,
            "assigned_staff_name": self.assigned_staff_name,
            "declined_by": self.declined_by,
            "created_at": self.created_at.isoformat(),
            "accepted_at": self.accepted_at.isoformat() if self.accepted_at else None,
            "arrived_at": self.arrived_at.isoformat() if self.arrived_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "cancelled_at": self.cancelled_at.isoformat() if self.cancelled_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ServiceRequest":
        def parse_dt(val):
            return datetime.fromisoformat(val) if val else None

        obj = cls(
            room_number=data["room_number"],
            room_name=data["room_name"],
            service_type=data["service_type"],
        )
        obj.request_id = data["request_id"]
        obj.state = data["state"]
        obj.assigned_staff_id = data.get("assigned_staff_id")
        obj.assigned_staff_name = data.get("assigned_staff_name")
        obj.declined_by = data.get("declined_by", [])
        obj.created_at = parse_dt(data["created_at"]) or datetime.now()
        obj.accepted_at = parse_dt(data.get("accepted_at"))
        obj.arrived_at = parse_dt(data.get("arrived_at"))
        obj.completed_at = parse_dt(data.get("completed_at"))
        obj.cancelled_at = parse_dt(data.get("cancelled_at"))
        return obj
