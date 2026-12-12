"""Courier booking model."""

from utils.validation import required_text, validate_weight


class Courier:
    def __init__(
        self,
        tracking_id,
        sender_id,
        sender,
        receiver,
        parcel_type,
        weight,
        booking_date,
        estimated_delivery_date,
        destination,
        delivery_charge,
        status="Booked",
    ):
        self.tracking_id = required_text(tracking_id, "Tracking ID")
        self.sender_id = sender_id
        self.sender = self._validate_contact(sender, "Sender")
        self.receiver = self._validate_contact(receiver, "Receiver")
        self.parcel_type = required_text(parcel_type, "Parcel type")
        self.weight = validate_weight(weight)
        self.booking_date = required_text(booking_date, "Booking date")
        self.estimated_delivery_date = required_text(
            estimated_delivery_date, "Estimated delivery date"
        )
        self.destination = required_text(destination, "Destination")
        self.delivery_charge = round(float(delivery_charge), 2)
        self.status = required_text(status, "Delivery status")

    @staticmethod
    def _validate_contact(contact, label):
        if not isinstance(contact, dict):
            raise ValueError("{} information must be an object.".format(label))
        keys = ("name", "mobile", "email", "address")
        result = {}
        for key in keys:
            result[key] = required_text(contact.get(key), "{} {}".format(label, key))
        return result

    def to_dict(self):
        return {
            "tracking_id": self.tracking_id,
            "sender_id": self.sender_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "parcel_type": self.parcel_type,
            "weight": self.weight,
            "booking_date": self.booking_date,
            "estimated_delivery_date": self.estimated_delivery_date,
            "destination": self.destination,
            "delivery_charge": self.delivery_charge,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, record):
        return cls(
            record["tracking_id"],
            record.get("sender_id"),
            record["sender"],
            record["receiver"],
            record["parcel_type"],
            record["weight"],
            record["booking_date"],
            record["estimated_delivery_date"],
            record["destination"],
            record["delivery_charge"],
            record.get("status", "Booked"),
        )
