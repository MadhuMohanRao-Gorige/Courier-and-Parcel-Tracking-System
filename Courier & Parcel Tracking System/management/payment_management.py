"""Payment creation and receipt operations."""

from datetime import datetime

from models.payment import Payment
from utils.identifiers import generate_identifier
from utils.validation import validate_payment_method, validate_tracking_id


class PaymentManagement:
    def __init__(self, store, courier_management, clock=None):
        self.store = store
        self.courier_management = courier_management
        self.clock = clock or datetime.now

    def make_payment(self, tracking_id, method):
        tracking_id = validate_tracking_id(tracking_id)
        courier = self.courier_management.get_courier(tracking_id)
        method = validate_payment_method(method)
        payments = self.store.read_records()
        if any(
            payment.get("tracking_id") == tracking_id
            and payment.get("status") == "Paid"
            for payment in payments
        ):
            raise ValueError("This courier booking has already been paid.")
        payment = Payment(
            payment_id=generate_identifier(
                "PAY", (record.get("payment_id", "") for record in payments)
            ),
            tracking_id=tracking_id,
            amount=courier.delivery_charge,
            method=method,
            status="Paid",
            timestamp=self.clock().strftime("%Y-%m-%d %H:%M:%S"),
        )
        payments.append(payment.to_dict())
        self.store.write_records(payments)
        return payment

    def get_receipt(self, tracking_id):
        tracking_id = validate_tracking_id(tracking_id)
        for record in self.store.read_records():
            if record.get("tracking_id") == tracking_id:
                return Payment.from_dict(record)
        raise ValueError("Payment receipt not found.")
