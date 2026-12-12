"""Parcel tracking event model."""

from utils.validation import required_text, validate_status


class TrackingEvent:
    def __init__(self, status, timestamp, note=""):
        self.status = validate_status(status)
        self.timestamp = required_text(timestamp, "Tracking timestamp")
        self.note = note.strip() if isinstance(note, str) else ""

    def to_dict(self):
        return {
            "status": self.status,
            "timestamp": self.timestamp,
            "note": self.note,
        }

    @classmethod
    def from_dict(cls, record):
        return cls(record["status"], record["timestamp"], record.get("note", ""))
