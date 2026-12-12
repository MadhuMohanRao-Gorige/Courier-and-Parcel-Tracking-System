"""Courier booking and administration operations."""

from datetime import date, timedelta

from models.courier import Courier
from utils.identifiers import generate_tracking_id
from utils.validation import (
    required_text,
    validate_name,
    validate_mobile,
    validate_email,
    validate_tracking_id,
    validate_weight,
)


class CourierManagement:
    def __init__(self, store, tracking_management=None):
        self.store = store
        self.tracking_management = tracking_management

    @staticmethod
    def calculate_delivery_charge(weight):
        return round(50.0 + (validate_weight(weight) * 20.0), 2)

    def book_courier(
        self,
        sender,
        receiver,
        parcel_type,
        weight,
        destination,
        sender_id=None,
        booking_date=None,
    ):
        weight = validate_weight(weight)
        sender_data = self._contact(sender, "Sender")
        receiver_data = self._contact(receiver, "Receiver")
        parcel_type = required_text(parcel_type, "Parcel type")
        destination = required_text(destination, "Destination")
        booking_day = booking_date or date.today().isoformat()
        try:
            booked = date.fromisoformat(booking_day)
        except (TypeError, ValueError):
            raise ValueError("Booking date must use YYYY-MM-DD format.")
        records = self.store.read_records()
        tracking_id = generate_tracking_id(
            record.get("tracking_id", "") for record in records
        )
        courier = Courier(
            tracking_id=tracking_id,
            sender_id=sender_id,
            sender=sender_data,
            receiver=receiver_data,
            parcel_type=parcel_type,
            weight=weight,
            booking_date=booked.isoformat(),
            estimated_delivery_date=(booked + timedelta(days=5)).isoformat(),
            destination=destination,
            delivery_charge=self.calculate_delivery_charge(weight),
        )
        records.append(courier.to_dict())
        self.store.write_records(records)
        if self.tracking_management:
            self.tracking_management.initialize_tracking(tracking_id)
        return courier

    @staticmethod
    def _contact(contact, label):
        if not isinstance(contact, dict):
            raise ValueError("{} information must be provided.".format(label))
        return {
            "name": validate_name(contact.get("name")),
            "mobile": validate_mobile(contact.get("mobile")),
            "email": validate_email(contact.get("email")),
            "address": required_text(contact.get("address"), "{} address".format(label)),
        }

    def get_courier(self, tracking_id):
        tracking_id = validate_tracking_id(tracking_id)
        for record in self.store.read_records():
            if record.get("tracking_id") == tracking_id:
                return Courier.from_dict(record)
        raise ValueError("Courier booking not found.")

    def list_couriers(self, status=None):
        records = self.store.read_records()
        if status:
            records = [record for record in records if record.get("status") == status]
        return [Courier.from_dict(record) for record in records]

    def list_for_customer(self, customer_id):
        customer_id = required_text(customer_id, "Customer ID").upper()
        return [
            courier
            for courier in self.list_couriers()
            if (courier.sender_id or "").upper() == customer_id
        ]

    def update_courier(self, tracking_id, updates):
        tracking_id = validate_tracking_id(tracking_id)
        allowed = {"destination", "parcel_type", "weight"}
        if not isinstance(updates, dict) or not updates or not set(updates).issubset(allowed):
            raise ValueError("Update destination, parcel_type, and/or weight only.")
        records = self.store.read_records()
        for record in records:
            if record.get("tracking_id") == tracking_id:
                if record.get("status") in ("Delivered", "Cancelled"):
                    raise ValueError("Delivered or cancelled bookings cannot be edited.")
                if "destination" in updates:
                    record["destination"] = required_text(
                        updates["destination"], "Destination"
                    )
                if "parcel_type" in updates:
                    record["parcel_type"] = required_text(
                        updates["parcel_type"], "Parcel type"
                    )
                if "weight" in updates:
                    record["weight"] = validate_weight(updates["weight"])
                    record["delivery_charge"] = self.calculate_delivery_charge(
                        record["weight"]
                    )
                self.store.write_records(records)
                return Courier.from_dict(record)
        raise ValueError("Courier booking not found.")

    def delete_courier(self, tracking_id):
        tracking_id = validate_tracking_id(tracking_id)
        records = self.store.read_records()
        updated = [item for item in records if item.get("tracking_id") != tracking_id]
        if len(updated) == len(records):
            raise ValueError("Courier booking not found.")
        self.store.write_records(updated)
        if self.tracking_management:
            tracking_records = self.tracking_management.tracking_store.read_records()
            tracking_records = [
                item for item in tracking_records if item.get("tracking_id") != tracking_id
            ]
            self.tracking_management.tracking_store.write_records(tracking_records)
