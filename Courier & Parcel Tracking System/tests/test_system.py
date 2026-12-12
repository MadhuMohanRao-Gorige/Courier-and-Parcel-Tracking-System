"""Focused tests for registration, booking, tracking, payments, and persistence."""

import os
import tempfile
import unittest
from datetime import datetime

from management.courier_management import CourierManagement
from management.customer_management import CustomerManagement
from management.payment_management import PaymentManagement
from management.tracking_management import TrackingManagement
from utils.file_handler import DataStoreError, JsonFileStore
from utils.identifiers import generate_tracking_id


class CourierSystemTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        root = self.temporary_directory.name
        self.customer_store = JsonFileStore(os.path.join(root, "customers.json"))
        self.courier_store = JsonFileStore(os.path.join(root, "couriers.json"))
        self.tracking_store = JsonFileStore(os.path.join(root, "tracking.json"))
        self.payment_store = JsonFileStore(os.path.join(root, "payments.json"))
        fixed_time = lambda: datetime(2026, 1, 2, 12, 30, 0)
        self.customers = CustomerManagement(self.customer_store)
        self.tracking = TrackingManagement(
            self.tracking_store, self.courier_store, clock=fixed_time
        )
        self.couriers = CourierManagement(self.courier_store, self.tracking)
        self.payments = PaymentManagement(
            self.payment_store, self.couriers, clock=fixed_time
        )

    def register_sender(self):
        return self.customers.register_customer(
            "Alex Morgan",
            "9876543210",
            "alex@example.com",
            "12 Main Street",
        )

    def book_sample(self, sender=None, weight=2):
        sender = sender or self.register_sender()
        sender_contact = {
            "name": sender.name,
            "mobile": sender.mobile,
            "email": sender.email,
            "address": sender.address,
        }
        receiver = {
            "name": "Jamie Taylor",
            "mobile": "9123456789",
            "email": "jamie@example.com",
            "address": "44 Park Road",
        }
        return self.couriers.book_courier(
            sender_contact,
            receiver,
            "Box",
            weight,
            "Hyderabad",
            sender_id=sender.customer_id,
            booking_date="2026-01-02",
        )

    def test_customer_registration_and_duplicate_detection(self):
        customer = self.register_sender()
        self.assertTrue(customer.customer_id.startswith("CUS-"))
        self.assertEqual(self.customers.get_customer(customer.customer_id).email,
                         "alex@example.com")
        with self.assertRaisesRegex(ValueError, "email is already registered"):
            self.customers.register_customer(
                "Another Person", "9123456789", "ALEX@example.com", "Somewhere"
            )

    def test_invalid_customer_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            self.customers.register_customer("", "9876543210", "a@b.com", "Address")
        with self.assertRaises(ValueError):
            self.customers.register_customer(
                "Alex Morgan", "123", "alex@example.com", "Address"
            )

    def test_tracking_id_is_unique_and_has_expected_shape(self):
        first = generate_tracking_id([])
        second = generate_tracking_id([first])
        self.assertRegex(first, r"^TRK-[A-F0-9]{10}$")
        self.assertNotEqual(first, second)

    def test_booking_tracking_history_and_status_updates(self):
        courier = self.book_sample()
        self.assertEqual(courier.delivery_charge, 90.0)
        self.assertEqual(courier.estimated_delivery_date, "2026-01-07")
        history = self.tracking.get_history(courier.tracking_id)
        self.assertEqual([event.status for event in history], ["Booked"])

        updated = self.tracking.update_status(
            courier.tracking_id, "In Transit", "Departed sorting center"
        )
        self.assertEqual(updated.status, "In Transit")
        self.assertEqual(self.couriers.get_courier(courier.tracking_id).status,
                         "In Transit")
        self.assertEqual(len(self.tracking.get_history(courier.tracking_id)), 2)

    def test_status_update_rejects_unknown_booking_and_bad_status(self):
        with self.assertRaises(ValueError):
            self.tracking.update_status("TRK-0123456789", "In Transit")
        courier = self.book_sample()
        with self.assertRaises(ValueError):
            self.tracking.update_status(courier.tracking_id, "At the moon")

    def test_payment_calculation_receipt_and_duplicate_payment(self):
        courier = self.book_sample(weight=1.5)
        self.assertEqual(self.couriers.calculate_delivery_charge(1.5), 80.0)
        payment = self.payments.make_payment(courier.tracking_id, "upi")
        self.assertEqual(payment.amount, 80.0)
        self.assertEqual(payment.method, "UPI")
        self.assertEqual(self.payments.get_receipt(courier.tracking_id).status, "Paid")
        with self.assertRaisesRegex(ValueError, "already been paid"):
            self.payments.make_payment(courier.tracking_id, "Cash")
        with self.assertRaises(ValueError):
            self.payments.make_payment(courier.tracking_id, "Cheque")

    def test_invalid_weight_and_tracking_id_are_rejected(self):
        with self.assertRaises(ValueError):
            self.couriers.calculate_delivery_charge(0)
        with self.assertRaises(ValueError):
            self.couriers.get_courier("not-a-tracking-id")

    def test_json_data_persists_after_reopening_store(self):
        customer = self.register_sender()
        courier = self.book_sample(customer, weight=3)
        reopened = JsonFileStore(self.courier_store.file_path)
        self.assertEqual(reopened.read_records()[0]["tracking_id"], courier.tracking_id)
        customer_reopened = JsonFileStore(self.customer_store.file_path)
        self.assertEqual(
            customer_reopened.read_records()[0]["customer_id"], customer.customer_id
        )

    def test_customer_booking_history_and_delete(self):
        customer = self.register_sender()
        courier = self.book_sample(customer)
        self.assertEqual(
            len(self.couriers.list_for_customer(customer.customer_id)), 1
        )
        self.couriers.delete_courier(courier.tracking_id)
        self.assertEqual(self.couriers.list_for_customer(customer.customer_id), [])
        self.assertEqual(self.tracking_store.read_records(), [])

    def test_missing_json_file_is_created_automatically(self):
        path = os.path.join(self.temporary_directory.name, "new", "records.json")
        store = JsonFileStore(path)
        self.assertTrue(os.path.isfile(path))
        self.assertEqual(store.read_records(), [])

    def test_json_file_with_wrong_top_level_type_is_reported(self):
        self.courier_store.write_records([])
        with open(self.courier_store.file_path, "w", encoding="utf-8") as data_file:
            data_file.write('{"not": "a list"}')
        with self.assertRaisesRegex(DataStoreError, "must contain a JSON list"):
            self.courier_store.read_records()


if __name__ == "__main__":
    unittest.main()
