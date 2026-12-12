"""Console entry point for the Courier & Parcel Tracking System."""

import os

from management.courier_management import CourierManagement
from management.customer_management import CustomerManagement
from management.payment_management import PaymentManagement
from management.tracking_management import TrackingManagement
from utils.file_handler import DataStoreError, JsonFileStore
from utils.validation import (
    STATUSES,
    validate_menu_choice,
    validate_payment_method,
)


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def build_services(data_directory):
    """Create the JSON stores and service objects used by the menus."""
    customer_store = JsonFileStore(os.path.join(data_directory, "customers.json"))
    courier_store = JsonFileStore(os.path.join(data_directory, "couriers.json"))
    tracking_store = JsonFileStore(os.path.join(data_directory, "tracking.json"))
    payment_store = JsonFileStore(os.path.join(data_directory, "payments.json"))
    tracking_service = TrackingManagement(tracking_store, courier_store)
    courier_service = CourierManagement(courier_store, tracking_service)
    return {
        "customers": CustomerManagement(customer_store),
        "couriers": courier_service,
        "tracking": tracking_service,
        "payments": PaymentManagement(payment_store, courier_service),
    }


def print_customer(customer):
    print("\nCustomer ID: {}".format(customer.customer_id))
    print("Name: {}".format(customer.name))
    print("Mobile: {}".format(customer.mobile))
    print("Email: {}".format(customer.email))
    print("Address: {}".format(customer.address))


def print_courier(courier):
    print("\nTracking ID: {}".format(courier.tracking_id))
    print("Status: {}".format(courier.status))
    print("Sender: {} | {} | {}".format(
        courier.sender["name"], courier.sender["mobile"], courier.sender["email"]
    ))
    print("Sender address: {}".format(courier.sender["address"]))
    print("Receiver: {} | {} | {}".format(
        courier.receiver["name"], courier.receiver["mobile"], courier.receiver["email"]
    ))
    print("Receiver address: {}".format(courier.receiver["address"]))
    print("Parcel: {} ({:.2f} kg)".format(courier.parcel_type, courier.weight))
    print("Destination: {}".format(courier.destination))
    print("Booked: {}".format(courier.booking_date))
    print("Estimated delivery: {}".format(courier.estimated_delivery_date))
    print("Delivery charge: Rs. {:.2f}".format(courier.delivery_charge))


def register_customer(services):
    print("\n--- Customer Registration ---")
    customer = services["customers"].register_customer(
        input("Full name: "),
        input("Mobile number: "),
        input("Email: "),
        input("Address: "),
    )
    print("Registration successful.")
    print_customer(customer)


def book_courier(services):
    print("\n--- Book a Courier ---")
    customer_id = input("Registered sender customer ID: ").strip().upper()
    customer = services["customers"].get_customer(customer_id)
    sender = {
        "name": customer.name,
        "mobile": customer.mobile,
        "email": customer.email,
        "address": customer.address,
    }
    receiver = {
        "name": input("Receiver full name: "),
        "mobile": input("Receiver mobile number: "),
        "email": input("Receiver email: "),
        "address": input("Receiver address: "),
    }
    method = validate_payment_method(input("Payment method (Cash/UPI/Card): "))
    courier = services["couriers"].book_courier(
        sender=sender,
        receiver=receiver,
        parcel_type=input("Parcel type (Document/Box/etc.): "),
        weight=input("Parcel weight in kg: "),
        destination=input("Destination city/address: "),
        sender_id=customer.customer_id,
    )
    print("\nBooking successful.")
    print_courier(courier)
    payment = services["payments"].make_payment(courier.tracking_id, method)
    print_receipt(payment)


def print_receipt(payment):
    print("\n--- Payment Receipt ---")
    print("Receipt ID: {}".format(payment.payment_id))
    print("Tracking ID: {}".format(payment.tracking_id))
    print("Amount: Rs. {:.2f}".format(payment.amount))
    print("Method: {}".format(payment.method))
    print("Payment status: {}".format(payment.status))
    print("Paid at: {}".format(payment.timestamp))


def track_parcel(services, tracking_id=None):
    if not tracking_id:
        tracking_id = input("Enter tracking ID: ")
    courier = services["couriers"].get_courier(tracking_id)
    print_courier(courier)
    print("\nTracking history:")
    for event in services["tracking"].get_history(courier.tracking_id):
        print("- {} | {} | {}".format(event.timestamp, event.status, event.note))
    try:
        print_receipt(services["payments"].get_receipt(courier.tracking_id))
    except ValueError:
        print("Payment: not recorded")


def view_customer_history(services):
    customer_id = input("Customer ID: ").strip().upper()
    print_customer(services["customers"].get_customer(customer_id))
    bookings = services["couriers"].list_for_customer(customer_id)
    if not bookings:
        print("No courier bookings found for this customer.")
        return
    print("\nBooking history:")
    for courier in bookings:
        print(
            "{} | {} | {} | Rs. {:.2f}".format(
                courier.tracking_id,
                courier.booking_date,
                courier.status,
                courier.delivery_charge,
            )
        )


def admin_login(services):
    print("\n--- Admin Login ---")
    username = input("Username: ")
    password = input("Password: ")
    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        print("Invalid username or password.")
        return
    admin_menu(services)


def admin_menu(services):
    while True:
        print(
            "\n--- Admin Menu ---\n"
            "1. View all courier bookings\n"
            "2. Add courier booking\n"
            "3. Update courier booking\n"
            "4. Delete courier booking\n"
            "5. Update parcel delivery status\n"
            "6. View customers\n"
            "7. View delivered parcels\n"
            "8. View pending parcels\n"
            "9. View cancelled parcels\n"
            "10. Return to main menu"
        )
        try:
            choice = validate_menu_choice(input("Choose an option: "), 1, 10)
            if choice == 1:
                couriers = services["couriers"].list_couriers()
                if not couriers:
                    print("No courier bookings found.")
                for courier in couriers:
                    print_courier(courier)
            elif choice == 2:
                book_courier(services)
            elif choice == 3:
                update_courier(services)
            elif choice == 4:
                tracking_id = input("Tracking ID to delete: ")
                services["couriers"].delete_courier(tracking_id)
                print("Courier booking deleted.")
            elif choice == 5:
                update_status(services)
            elif choice == 6:
                customers = services["customers"].list_customers()
                if not customers:
                    print("No customers registered.")
                for customer in customers:
                    print_customer(customer)
            elif choice in (7, 8, 9):
                status = {7: "Delivered", 8: None, 9: "Cancelled"}[choice]
                couriers = services["couriers"].list_couriers(status)
                if choice == 8:
                    couriers = [
                        item for item in couriers
                        if item.status not in ("Delivered", "Cancelled")
                    ]
                if not couriers:
                    print("No matching parcels found.")
                for courier in couriers:
                    print_courier(courier)
            else:
                return
        except (ValueError, DataStoreError) as error:
            print("Error: {}".format(error))


def update_courier(services):
    tracking_id = input("Tracking ID to update: ")
    print("Leave a field blank to keep its current value.")
    updates = {}
    destination = input("New destination: ").strip()
    parcel_type = input("New parcel type: ").strip()
    weight = input("New weight in kg: ").strip()
    if destination:
        updates["destination"] = destination
    if parcel_type:
        updates["parcel_type"] = parcel_type
    if weight:
        updates["weight"] = weight
    courier = services["couriers"].update_courier(tracking_id, updates)
    print("Booking updated.")
    print_courier(courier)


def update_status(services):
    tracking_id = input("Tracking ID: ")
    print("Available statuses: {}".format(", ".join(STATUSES)))
    status = input("New status: ")
    note = input("Tracking note (optional): ")
    event = services["tracking"].update_status(tracking_id, status, note)
    print("Status updated to {} at {}.".format(event.status, event.timestamp))


def main_menu(services):
    while True:
        print(
            "\n=== Courier & Parcel Tracking System ===\n"
            "1. Admin Login\n"
            "2. Customer Registration\n"
            "3. Book Courier\n"
            "4. Track Parcel\n"
            "5. View Courier Details\n"
            "6. View Customer History\n"
            "7. Exit"
        )
        try:
            choice = validate_menu_choice(input("Choose an option: "), 1, 7)
            if choice == 1:
                admin_login(services)
            elif choice == 2:
                register_customer(services)
            elif choice == 3:
                book_courier(services)
            elif choice == 4:
                track_parcel(services)
            elif choice == 5:
                courier = services["couriers"].get_courier(
                    input("Enter tracking ID: ")
                )
                print_courier(courier)
            elif choice == 6:
                view_customer_history(services)
            else:
                print("Thank you for using the tracking system.")
                return
        except (ValueError, DataStoreError) as error:
            print("Error: {}".format(error))


def main():
    data_directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    try:
        main_menu(build_services(data_directory))
    except DataStoreError as error:
        print("Application could not start: {}".format(error))
    finally:
        print("Application session closed.")


if __name__ == "__main__":
    main()
