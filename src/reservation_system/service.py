"""Application service for reservation operations."""

from __future__ import annotations

from dataclasses import fields
from typing import Any

from .models import Customer, Hotel, Reservation
from .storage import JsonStorage


class ReservationSystem:
    """Coordinates hotel, customer and reservation operations."""

    def __init__(self, storage: JsonStorage):
        self.storage = storage
        self.hotels: dict[str, Hotel] = {}
        self.customers: dict[str, Customer] = {}
        self.reservations: dict[str, Reservation] = {}
        self._load_data()

    def create_hotel(self, hotel: Hotel) -> None:
        """Create and persist a hotel."""
        if hotel.hotel_id in self.hotels:
            raise ValueError("Hotel already exists.")
        if hotel.total_rooms <= 0:
            raise ValueError("Hotel must have at least one room.")

        self.hotels[hotel.hotel_id] = hotel
        self._persist_hotels()

    def delete_hotel(self, hotel_id: str) -> None:
        """Delete a hotel only if it has no active reservations."""
        if hotel_id not in self.hotels:
            raise ValueError("Hotel does not exist.")
        if any(
            reservation.hotel_id == hotel_id and reservation.status == "active"
            for reservation in self.reservations.values()
        ):
            raise ValueError("Hotel has active reservations.")

        del self.hotels[hotel_id]
        self._persist_hotels()

    def display_hotel_information(self, hotel_id: str) -> dict[str, Any]:
        """Return hotel details."""
        hotel = self.hotels.get(hotel_id)
        if hotel is None:
            raise ValueError("Hotel does not exist.")
        return hotel.to_dict()

    def modify_hotel_information(self, hotel_id: str, **updates: Any) -> Hotel:
        """Update hotel fields and persist changes."""
        hotel = self.hotels.get(hotel_id)
        if hotel is None:
            raise ValueError("Hotel does not exist.")

        allowed_fields = {
            field.name for field in fields(Hotel) if field.name != "hotel_id"
        }
        for key, value in updates.items():
            if key not in allowed_fields:
                raise ValueError(f"Invalid hotel field: {key}")
            setattr(hotel, key, value)

        if hotel.total_rooms <= 0:
            raise ValueError("Hotel must have at least one room.")

        self._persist_hotels()
        return hotel

    def create_customer(self, customer: Customer) -> None:
        """Create and persist a customer."""
        if customer.customer_id in self.customers:
            raise ValueError("Customer already exists.")

        self.customers[customer.customer_id] = customer
        self._persist_customers()

    def delete_customer(self, customer_id: str) -> None:
        """Delete a customer only if it has no active reservations."""
        if customer_id not in self.customers:
            raise ValueError("Customer does not exist.")
        if any(
            reservation.customer_id == customer_id and reservation.status == "active"
            for reservation in self.reservations.values()
        ):
            raise ValueError("Customer has active reservations.")

        del self.customers[customer_id]
        self._persist_customers()

    def display_customer_information(self, customer_id: str) -> dict[str, Any]:
        """Return customer details."""
        customer = self.customers.get(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")
        return customer.to_dict()

    def modify_customer_information(self, customer_id: str, **updates: Any) -> Customer:
        """Update customer fields and persist changes."""
        customer = self.customers.get(customer_id)
        if customer is None:
            raise ValueError("Customer does not exist.")

        allowed_fields = {
            field.name for field in fields(Customer) if field.name != "customer_id"
        }
        for key, value in updates.items():
            if key not in allowed_fields:
                raise ValueError(f"Invalid customer field: {key}")
            setattr(customer, key, value)

        self._persist_customers()
        return customer

    def create_reservation(self, reservation: Reservation) -> None:
        """Create and persist a reservation."""
        if reservation.reservation_id in self.reservations:
            raise ValueError("Reservation already exists.")
        self._validate_reservation_data(reservation)

        self.reservations[reservation.reservation_id] = reservation
        self._persist_reservations()

    def reserve_room(
        self, reservation_id: str, customer_id: str, hotel_id: str, room_number: int
    ) -> None:
        """Create a reservation for a specific room."""
        reservation = Reservation(
            reservation_id=reservation_id,
            customer_id=customer_id,
            hotel_id=hotel_id,
            room_number=room_number,
            status="active",
        )
        self.create_reservation(reservation)

    def cancel_reservation(self, reservation_id: str) -> None:
        """Cancel an existing reservation."""
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise ValueError("Reservation does not exist.")
        if reservation.status != "active":
            raise ValueError("Reservation is not active.")

        reservation.status = "canceled"
        self._persist_reservations()

    def _validate_reservation_data(self, reservation: Reservation) -> None:
        """Validate customer, hotel and room constraints."""
        if reservation.customer_id not in self.customers:
            raise ValueError("Customer does not exist.")
        if reservation.hotel_id not in self.hotels:
            raise ValueError("Hotel does not exist.")

        hotel = self.hotels[reservation.hotel_id]
        if reservation.room_number < 1 or reservation.room_number > hotel.total_rooms:
            raise ValueError("Room number is out of range.")

        room_is_taken = any(
            item.hotel_id == reservation.hotel_id
            and item.room_number == reservation.room_number
            and item.status == "active"
            for item in self.reservations.values()
        )
        if room_is_taken:
            raise ValueError("Room is already reserved.")

    def _load_data(self) -> None:
        """Load all entities from storage handling invalid records."""
        for record in self.storage.load_records("hotels"):
            try:
                hotel = self._hotel_from_record(record)
                self.hotels[hotel.hotel_id] = hotel
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Invalid hotel record skipped: {exc}")

        for record in self.storage.load_records("customers"):
            try:
                customer = self._customer_from_record(record)
                self.customers[customer.customer_id] = customer
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Invalid customer record skipped: {exc}")

        for record in self.storage.load_records("reservations"):
            try:
                reservation = self._reservation_from_record(record)
                self.reservations[reservation.reservation_id] = reservation
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Invalid reservation record skipped: {exc}")

    def _persist_hotels(self) -> None:
        self.storage.save_records(
            "hotels",
            [self.hotels[key].to_dict() for key in sorted(self.hotels)],
        )

    def _persist_customers(self) -> None:
        self.storage.save_records(
            "customers",
            [self.customers[key].to_dict() for key in sorted(self.customers)],
        )

    def _persist_reservations(self) -> None:
        self.storage.save_records(
            "reservations",
            [self.reservations[key].to_dict() for key in sorted(self.reservations)],
        )

    @staticmethod
    def _hotel_from_record(record: dict[str, Any]) -> Hotel:
        return Hotel(
            hotel_id=str(record["hotel_id"]),
            name=str(record["name"]),
            location=str(record["location"]),
            total_rooms=int(record["total_rooms"]),
        )

    @staticmethod
    def _customer_from_record(record: dict[str, Any]) -> Customer:
        return Customer(
            customer_id=str(record["customer_id"]),
            name=str(record["name"]),
            email=str(record["email"]),
            phone=str(record["phone"]),
        )

    @staticmethod
    def _reservation_from_record(record: dict[str, Any]) -> Reservation:
        status = str(record.get("status", "active"))
        if status not in {"active", "canceled"}:
            raise ValueError("Invalid reservation status.")
        return Reservation(
            reservation_id=str(record["reservation_id"]),
            customer_id=str(record["customer_id"]),
            hotel_id=str(record["hotel_id"]),
            room_number=int(record["room_number"]),
            status=status,
        )
