"""Input validation functions shared by menus and services."""

import re


STATUSES = (
    "Booked",
    "Picked Up",
    "In Transit",
    "Out for Delivery",
    "Delivered",
    "Cancelled",
)
PAYMENT_METHODS = ("Cash", "UPI", "Card")


def required_text(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("{} cannot be empty.".format(field_name))
    return value.strip()


def validate_name(value):
    name = required_text(value, "Name")
    if len(name) < 2 or not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name):
        raise ValueError("Enter a valid name using letters and common punctuation.")
    return name


def validate_email(value):
    email = required_text(value, "Email").lower()
    if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email):
        raise ValueError("Enter a valid email address.")
    return email


def validate_mobile(value):
    mobile = required_text(value, "Mobile number")
    digits = re.sub(r"[\s()-]", "", mobile)
    if digits.startswith("+91"):
        digits = digits[3:]
    elif digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    if not re.fullmatch(r"[6-9]\d{9}", digits):
        raise ValueError("Enter a valid 10-digit Indian mobile number.")
    return digits


def validate_weight(value):
    try:
        weight = float(value)
    except (TypeError, ValueError):
        raise ValueError("Parcel weight must be a number.")
    if weight <= 0:
        raise ValueError("Parcel weight must be greater than zero.")
    return round(weight, 2)


def validate_tracking_id(value):
    tracking_id = required_text(value, "Tracking ID").upper()
    if not re.fullmatch(r"TRK-[A-F0-9]{10}", tracking_id):
        raise ValueError("Tracking ID must look like TRK-1A2B3C4D5E.")
    return tracking_id


def validate_status(value):
    status = required_text(value, "Delivery status").title()
    matching = {item.lower(): item for item in STATUSES}
    if status.lower() not in matching:
        raise ValueError("Choose a valid delivery status.")
    return matching[status.lower()]


def validate_payment_method(value):
    method = required_text(value, "Payment method").upper()
    matching = {item.upper(): item for item in PAYMENT_METHODS}
    if method not in matching:
        raise ValueError("Payment method must be Cash, UPI, or Card.")
    return matching[method]


def validate_menu_choice(value, minimum, maximum):
    try:
        choice = int(value)
    except (TypeError, ValueError):
        raise ValueError("Enter a menu number from {} to {}.".format(minimum, maximum))
    if choice < minimum or choice > maximum:
        raise ValueError("Enter a menu number from {} to {}.".format(minimum, maximum))
    return choice
