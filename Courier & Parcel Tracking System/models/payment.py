"""Payment and receipt model."""

from utils.validation import required_text, validate_payment_method


class Payment:
    def __init__(
        self, payment_id, tracking_id, amount, method, status, timestamp
    ):
        self.payment_id = required_text(payment_id, "Payment ID")
        self.tracking_id = required_text(tracking_id, "Tracking ID")
        self.amount = round(float(amount), 2)
        if self.amount < 0:
            raise ValueError("Payment amount cannot be negative.")
        self.method = validate_payment_method(method)
        self.status = required_text(status, "Payment status")
        self.timestamp = required_text(timestamp, "Payment date")

    def to_dict(self):
        return {
            "payment_id": self.payment_id,
            "tracking_id": self.tracking_id,
            "amount": self.amount,
            "method": self.method,
            "status": self.status,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, record):
        return cls(
            record["payment_id"],
            record["tracking_id"],
            record["amount"],
            record["method"],
            record["status"],
            record["timestamp"],
        )
