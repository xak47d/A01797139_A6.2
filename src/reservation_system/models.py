"""Domain models for the reservation system."""

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class Hotel:
    """Represents a hotel."""

    hotel_id: str
    name: str
    location: str
    total_rooms: int

    def to_dict(self) -> dict[str, str | int]:
        """Serialize this hotel to a dictionary."""
        return asdict(self)


@dataclass(slots=True)
class Customer:
    """Represents a customer."""

    customer_id: str
    name: str
    email: str
    phone: str

    def to_dict(self) -> dict[str, str]:
        """Serialize this customer to a dictionary."""
        return asdict(self)


@dataclass(slots=True)
class Reservation:
    """Represents a reservation."""

    reservation_id: str
    customer_id: str
    hotel_id: str
    room_number: int
    status: str = "active"

    def to_dict(self) -> dict[str, str | int]:
        """Serialize this reservation to a dictionary."""
        return asdict(self)
