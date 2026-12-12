"""Customer model."""

from utils.validation import validate_email, validate_mobile, validate_name, required_text


class Customer:
    def __init__(self, customer_id, name, mobile, email, address):
        self.customer_id = required_text(customer_id, "Customer ID")
        self._name = validate_name(name)
        self._mobile = validate_mobile(mobile)
        self._email = validate_email(email)
        self._address = required_text(address, "Address")

    @property
    def name(self):
        return self._name

    @property
    def mobile(self):
        return self._mobile

    @property
    def email(self):
        return self._email

    @property
    def address(self):
        return self._address

    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "mobile": self.mobile,
            "email": self.email,
            "address": self.address,
        }

    @classmethod
    def from_dict(cls, record):
        return cls(
            record["customer_id"],
            record["name"],
            record["mobile"],
            record["email"],
            record["address"],
        )
