"""Unit tests for the reservation system."""

from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.reservation_system import (
    Customer,
    Hotel,
    JsonStorage,
    Reservation,
    ReservationSystem,
)


class ReservationSystemTestCase(unittest.TestCase):
    """Test suite for reservation operations."""

    def setUp(self) -> None:
        """Create an isolated storage folder for each test."""
        self.data_path = Path(tempfile.mkdtemp(prefix="reservation_tests_"))
        self.addCleanup(shutil.rmtree, self.data_path)
        self.system = ReservationSystem(JsonStorage(self.data_path))

    def _seed_hotel_customer(self) -> None:
        self.system.create_hotel(Hotel("H100", "Sierra Inn", "CDMX", 3))
        self.system.create_customer(
            Customer("C100", "Luis Perez", "luis@example.com", "5512345678")
        )

    def test_create_display_modify_delete_hotel(self) -> None:
        """Hotel CRUD should persist and return expected values."""
        self.system.create_hotel(Hotel("H001", "Pacifica", "Cancun", 10))

        info = self.system.display_hotel_information("H001")
        self.assertEqual(info["name"], "Pacifica")

        updated = self.system.modify_hotel_information("H001", name="Pacifica Plus")
        self.assertEqual(updated.name, "Pacifica Plus")

        self.system.delete_hotel("H001")
        self.assertNotIn("H001", self.system.hotels)

    def test_create_display_modify_delete_customer(self) -> None:
        """Customer CRUD should persist and return expected values."""
        self.system.create_customer(
            Customer("C001", "Maria Diaz", "maria@example.com", "8188881111")
        )

        info = self.system.display_customer_information("C001")
        self.assertEqual(info["email"], "maria@example.com")

        updated = self.system.modify_customer_information("C001", phone="8111112222")
        self.assertEqual(updated.phone, "8111112222")

        self.system.delete_customer("C001")
        self.assertNotIn("C001", self.system.customers)

    def test_create_and_cancel_reservation(self) -> None:
        """Reservation can be created and later canceled."""
        self._seed_hotel_customer()
        self.system.reserve_room("R100", "C100", "H100", 2)

        reservation = self.system.reservations["R100"]
        self.assertEqual(reservation.status, "active")

        self.system.cancel_reservation("R100")
        self.assertEqual(self.system.reservations["R100"].status, "canceled")

    def test_prevent_double_booking_same_room(self) -> None:
        """System rejects booking an already active room."""
        self._seed_hotel_customer()
        self.system.reserve_room("R101", "C100", "H100", 1)

        with self.assertRaises(ValueError):
            self.system.reserve_room("R102", "C100", "H100", 1)

    def test_reject_reservation_with_invalid_room(self) -> None:
        """System rejects room numbers outside hotel range."""
        self._seed_hotel_customer()
        with self.assertRaises(ValueError):
            self.system.create_reservation(
                Reservation("R103", "C100", "H100", room_number=99)
            )

    def test_reject_delete_hotel_with_active_reservation(self) -> None:
        """Cannot delete hotel while there is an active reservation."""
        self._seed_hotel_customer()
        self.system.reserve_room("R104", "C100", "H100", 3)
        with self.assertRaises(ValueError):
            self.system.delete_hotel("H100")

    def test_reject_delete_customer_with_active_reservation(self) -> None:
        """Cannot delete customer while there is an active reservation."""
        self._seed_hotel_customer()
        self.system.reserve_room("R105", "C100", "H100", 2)
        with self.assertRaises(ValueError):
            self.system.delete_customer("C100")

    def test_load_invalid_records_and_continue_execution(self) -> None:
        """System prints errors for invalid file data and keeps valid records."""
        hotels_file = self.data_path / "hotels.json"
        customers_file = self.data_path / "customers.json"
        reservations_file = self.data_path / "reservations.json"

        hotels_file.write_text(
            json.dumps(
                [
                    {
                        "hotel_id": "H200",
                        "name": "Valle Hotel",
                        "location": "Puebla",
                        "total_rooms": 5,
                    },
                    "invalid",
                    {"hotel_id": "broken"},
                ]
            ),
            encoding="utf-8",
        )
        customers_file.write_text("{}", encoding="utf-8")
        reservations_file.write_text("{not_valid_json", encoding="utf-8")

        output_buffer = io.StringIO()
        with redirect_stdout(output_buffer):
            loaded_system = ReservationSystem(JsonStorage(self.data_path))

        output = output_buffer.getvalue()
        self.assertIn("Invalid record in hotels.json", output)
        self.assertIn("Invalid top-level structure in customers.json", output)
        self.assertIn("Invalid JSON in reservations.json", output)
        self.assertIn("Invalid hotel record skipped", output)
        self.assertIn("H200", loaded_system.hotels)

    def test_reject_duplicate_hotel_and_invalid_total_rooms(self) -> None:
        """Hotel creation validates duplicates and room count."""
        self.system.create_hotel(Hotel("H300", "Nuevo", "GDL", 4))
        with self.assertRaises(ValueError):
            self.system.create_hotel(Hotel("H300", "Repetido", "GDL", 4))
        with self.assertRaises(ValueError):
            self.system.create_hotel(Hotel("H301", "Sin Cuartos", "GDL", 0))

    def test_reject_hotel_not_found_cases(self) -> None:
        """Hotel operations fail for unknown IDs and invalid fields."""
        with self.assertRaises(ValueError):
            self.system.display_hotel_information("H404")
        with self.assertRaises(ValueError):
            self.system.modify_hotel_information("H404", name="Nada")
        with self.assertRaises(ValueError):
            self.system.delete_hotel("H404")

        self.system.create_hotel(Hotel("H302", "Hotel Uno", "CDMX", 5))
        with self.assertRaises(ValueError):
            self.system.modify_hotel_information("H302", invalid_key="x")
        with self.assertRaises(ValueError):
            self.system.modify_hotel_information("H302", total_rooms=-1)

    def test_reject_customer_duplicates_and_missing_ids(self) -> None:
        """Customer operations validate duplicates and unknown IDs."""
        customer = Customer("C300", "Laura", "laura@example.com", "5500000000")
        self.system.create_customer(customer)
        with self.assertRaises(ValueError):
            self.system.create_customer(customer)
        with self.assertRaises(ValueError):
            self.system.display_customer_information("C404")
        with self.assertRaises(ValueError):
            self.system.modify_customer_information("C404", email="x@y.com")
        with self.assertRaises(ValueError):
            self.system.delete_customer("C404")
        with self.assertRaises(ValueError):
            self.system.modify_customer_information("C300", invalid_key="x")

    def test_reject_reservation_invalid_entities_and_states(self) -> None:
        """Reservation operations validate IDs, duplicates and status."""
        self._seed_hotel_customer()

        with self.assertRaises(ValueError):
            self.system.create_reservation(Reservation("R300", "C999", "H100", 1))
        with self.assertRaises(ValueError):
            self.system.create_reservation(Reservation("R301", "C100", "H999", 1))

        self.system.create_reservation(Reservation("R302", "C100", "H100", 1))
        with self.assertRaises(ValueError):
            self.system.create_reservation(Reservation("R302", "C100", "H100", 2))

        with self.assertRaises(ValueError):
            self.system.cancel_reservation("R999")

        self.system.cancel_reservation("R302")
        with self.assertRaises(ValueError):
            self.system.cancel_reservation("R302")

    def test_invalid_reservation_status_is_ignored_during_load(self) -> None:
        """Invalid status in storage should be reported and skipped."""
        (self.data_path / "hotels.json").write_text(
            json.dumps(
                [
                    {
                        "hotel_id": "H400",
                        "name": "Montana",
                        "location": "Saltillo",
                        "total_rooms": 2,
                    }
                ]
            ),
            encoding="utf-8",
        )
        (self.data_path / "customers.json").write_text(
            json.dumps(
                [
                    {
                        "customer_id": "C400",
                        "name": "Rosa",
                        "email": "rosa@example.com",
                        "phone": "8112345678",
                    }
                ]
            ),
            encoding="utf-8",
        )
        (self.data_path / "reservations.json").write_text(
            json.dumps(
                [
                    {
                        "reservation_id": "R400",
                        "customer_id": "C400",
                        "hotel_id": "H400",
                        "room_number": 1,
                        "status": "pending",
                    }
                ]
            ),
            encoding="utf-8",
        )

        output_buffer = io.StringIO()
        with redirect_stdout(output_buffer):
            loaded_system = ReservationSystem(JsonStorage(self.data_path))

        self.assertIn("Invalid reservation record skipped", output_buffer.getvalue())
        self.assertNotIn("R400", loaded_system.reservations)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    unittest.main()
