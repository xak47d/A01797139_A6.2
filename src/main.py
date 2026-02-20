"""Simple demonstration script for the reservation system."""

from pathlib import Path

from src.reservation_system import Customer, Hotel, JsonStorage, ReservationSystem


def main() -> None:
    """Run a tiny end-to-end example."""
    storage = JsonStorage(Path("data"))
    system = ReservationSystem(storage)

    hotel = Hotel("H001", "Hotel Central", "Monterrey", 5)
    customer = Customer("C001", "Ana Torres", "ana@example.com", "8181002000")

    if hotel.hotel_id not in system.hotels:
        system.create_hotel(hotel)
    if customer.customer_id not in system.customers:
        system.create_customer(customer)

    if "R001" not in system.reservations:
        system.reserve_room("R001", "C001", "H001", 1)

    print("Hotel:", system.display_hotel_information("H001"))
    print("Customer:", system.display_customer_information("C001"))


if __name__ == "__main__":
    main()
