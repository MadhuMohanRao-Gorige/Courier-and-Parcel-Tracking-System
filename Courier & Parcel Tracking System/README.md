# Courier & Parcel Tracking System

A beginner-friendly, menu-driven Python application for registering customers,
booking couriers, tracking delivery progress, and recording payments. All
permanent records are stored in local JSON files; no third-party packages or
database server are required.

## Problem statement

Small courier operations need a simple way to keep customer and shipment
details, calculate charges, record delivery updates, and let staff look up a
parcel. This project demonstrates those workflows in a self-contained
console application.

## Project objectives

- Apply object-oriented programming to customers, courier bookings, tracking
  events, and payments.
- Validate user and service input before saving it.
- Persist application data in JSON across restarts.
- Provide separate customer and administrator workflows.
- Demonstrate automated tests with Python's standard `unittest` module.

## Features

- Register customers with unique email addresses and mobile numbers.
- Book parcels for registered senders and generate unique tracking IDs.
- Calculate delivery charges at **Rs. 50 base + Rs. 20 per kg**.
- Estimate delivery five calendar days after booking.
- Track sender/receiver details, current status, and timestamped status history.
- Accept Cash, UPI, and Card payment records and print receipts.
- Admin tools to browse, add, update, and delete bookings; inspect customers;
  update delivery status; and filter delivered, pending, or cancelled parcels.
- Automatically create missing JSON data files and report invalid JSON clearly.

## Technologies and Python concepts

- Python 3.8 or newer; standard library only.
- Classes, constructors, instance methods, properties, and service composition.
- Functions, conditionals, loops, lists, dictionaries, and sets.
- Regular expressions and explicit validation.
- Exceptions, file handling, JSON serialization, and `unittest`.

## Project structure

```text
Courier_Parcel_Tracking_System/
├── main.py
├── README.md
├── models/
│   ├── __init__.py
│   ├── customer.py
│   ├── courier.py
│   ├── tracking.py
│   └── payment.py
├── management/
│   ├── __init__.py
│   ├── customer_management.py
│   ├── courier_management.py
│   ├── tracking_management.py
│   └── payment_management.py
├── utils/
│   ├── __init__.py
│   ├── validation.py
│   ├── file_handler.py
│   └── identifiers.py
├── data/
│   ├── customers.json
│   ├── couriers.json
│   ├── tracking.json
│   └── payments.json
└── tests/
    ├── __init__.py
    └── test_system.py
```

`models/` defines the record shapes. `management/` contains operations that
load, validate, and save those records. `utils/` shares validation, identifier,
and JSON storage code. `main.py` connects the services and displays menus.
Tests create isolated temporary data stores, so they do not modify the sample
or real application records.

## Requirements and installation

Install Python 3.8+ and make sure `python` is available in your terminal.
There are no packages to install.

### Run in VS Code

1. Open this project folder in VS Code.
2. Select a Python 3.8+ interpreter (`Python: Select Interpreter`).
3. Open the integrated terminal at the project root.
4. Run `python main.py`.

### Run in PyCharm

1. Open the project folder in PyCharm and select a Python 3.8+ interpreter.
2. Right-click `main.py` and choose **Run 'main'**, or use the terminal.
3. To run tests, right-click `tests/test_system.py` and choose **Run**.

The application creates files in `data/` automatically if they are missing.
Keep this folder to preserve your records. To start over, back up and then
empty the four JSON lists while the application is closed.

## Main menu and sample workflow

```text
=== Courier & Parcel Tracking System ===
1. Admin Login
2. Customer Registration
3. Book Courier
4. Track Parcel
5. View Courier Details
6. View Customer History
7. Exit
Choose an option: 2

--- Customer Registration ---
Full name: Alex Morgan
Mobile number: 9876543210
Email: alex@example.com
Address: 12 Main Street
Registration successful.
Customer ID: CUS-A1B2C3D4E5
```

The generated customer/tracking IDs use random hexadecimal characters; the
illustrative ID above is not a fixed value. Register a customer, then select
**Book Courier** and provide that customer ID as the sender. Provide receiver
details, parcel type, weight, destination, and payment method. The system
prints a tracking ID and receipt. Select **Track Parcel** to see parcel details
and its status history.

## Administrator demo login

- Username: `admin`
- Password: `admin123`

These are demonstration credentials for an academic, local console project,
not suitable for production use.

## Statuses

Bookings start at `Booked`. The supported statuses are `Booked`, `Picked Up`,
`In Transit`, `Out for Delivery`, `Delivered`, and `Cancelled`. The timestamp
and optional note are added to tracking history at every update. Delivered
and cancelled parcels are final in this demonstration.

## Run tests

From the project root:

```text
python -m unittest discover -s tests -v
```

Tests cover customer registration and duplicate detection, booking and
tracking IDs, status history, payment calculations and duplicate payments,
invalid input, file persistence, deletion, and automatic file creation.

## Future enhancements

- Add stronger administrator credential handling and role management.
- Record refunds and allow controlled re-opening of cancelled shipments.
- Add configurable rates, delivery zones, and business-day estimates.
- Add import/export, backups, audit reporting, and concurrent-write protection.
- Support international phone numbers and localized currencies.
