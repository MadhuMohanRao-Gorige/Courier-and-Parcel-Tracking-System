"""Customer registration and lookup operations."""

from models.customer import Customer
from utils.identifiers import generate_identifier
from utils.validation import validate_email, validate_mobile, validate_name, required_text


class CustomerManagement:
    def __init__(self, store):
        self.store = store

    def register_customer(self, name, mobile, email, address):
        name = validate_name(name)
        mobile = validate_mobile(mobile)
        email = validate_email(email)
        address = required_text(address, "Address")
        customers = self.store.read_records()
        for record in customers:
            if record.get("email", "").lower() == email:
                raise ValueError("A customer with this email is already registered.")
            if record.get("mobile") == mobile:
                raise ValueError("A customer with this mobile number is already registered.")
        customer_id = generate_identifier(
            "CUS", (record.get("customer_id", "") for record in customers)
        )
        customer = Customer(customer_id, name, mobile, email, address)
        customers.append(customer.to_dict())
        self.store.write_records(customers)
        return customer

    def get_customer(self, customer_id):
        customer_id = required_text(customer_id, "Customer ID").upper()
        for record in self.store.read_records():
            if record.get("customer_id", "").upper() == customer_id:
                return Customer.from_dict(record)
        raise ValueError("Customer not found.")

    def list_customers(self):
        return [Customer.from_dict(record) for record in self.store.read_records()]
