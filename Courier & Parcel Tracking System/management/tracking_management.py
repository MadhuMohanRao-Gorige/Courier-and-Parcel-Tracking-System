"""Tracking history and parcel delivery status operations."""

from datetime import datetime

from models.tracking import TrackingEvent
from utils.validation import validate_status, validate_tracking_id


class TrackingManagement:
    def __init__(self, tracking_store, courier_store, clock=None):
        self.tracking_store = tracking_store
        self.courier_store = courier_store
        self.clock = clock or datetime.now

    def initialize_tracking(self, tracking_id):
        tracking_id = validate_tracking_id(tracking_id)
        records = self.tracking_store.read_records()
        if any(record.get("tracking_id") == tracking_id for record in records):
            raise ValueError("Tracking history already exists.")
        records.append(
            {
                "tracking_id": tracking_id,
                "events": [
                    TrackingEvent("Booked", self._timestamp(), "Booking created").to_dict()
                ],
            }
        )
        self.tracking_store.write_records(records)

    def update_status(self, tracking_id, status, note=""):
        tracking_id = validate_tracking_id(tracking_id)
        status = validate_status(status)
        couriers = self.courier_store.read_records()
        courier = next(
            (item for item in couriers if item.get("tracking_id") == tracking_id), None
        )
        if courier is None:
            raise ValueError("Courier booking not found.")
        if courier.get("status") == "Delivered" or courier.get("status") == "Cancelled":
            raise ValueError("A delivered or cancelled parcel cannot change status.")
        tracking_records = self.tracking_store.read_records()
        history = next(
            (item for item in tracking_records if item.get("tracking_id") == tracking_id),
            None,
        )
        if history is None:
            history = {"tracking_id": tracking_id, "events": []}
            tracking_records.append(history)
        if not isinstance(history.get("events"), list):
            raise ValueError("Tracking history has an invalid data format.")
        event = TrackingEvent(status, self._timestamp(), note)
        history["events"].append(event.to_dict())
        courier["status"] = status
        self.tracking_store.write_records(tracking_records)
        self.courier_store.write_records(couriers)
        return event

    def get_history(self, tracking_id):
        tracking_id = validate_tracking_id(tracking_id)
        for record in self.tracking_store.read_records():
            if record.get("tracking_id") == tracking_id:
                events = record.get("events")
                if not isinstance(events, list):
                    raise ValueError("Tracking history has an invalid data format.")
                return [TrackingEvent.from_dict(event) for event in events]
        raise ValueError("Tracking history not found.")

    def _timestamp(self):
        return self.clock().strftime("%Y-%m-%d %H:%M:%S")
