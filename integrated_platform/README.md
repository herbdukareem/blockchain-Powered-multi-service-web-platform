# Integrated Blockchain‑Powered Multi‑Service Platform

This repository contains a reference implementation of an integrated
platform that combines secure file sharing, smart booking and transport
management on top of a lightweight blockchain ledger.  The goal of
this project is to demonstrate how multiple service domains can be
unified through a common immutable record of events while keeping
sensitive data off chain.

## Structure

```
integrated_platform/
├── main.py              # Main entry point (CLI and demo)
├── requirements.txt     # Runtime dependencies
├── README.md            # This documentation
|
├── blockchain/          # Core blockchain and smart contracts
│   ├── __init__.py
│   ├── blockchain.py    # Blockchain implementation
│   ├── transaction.py   # Transaction class definition
│   ├── smart_contracts/ # Domain‑specific smart contracts
│   │   ├── __init__.py
│   │   ├── file_sharing.py  # File sharing contract
│   │   ├── booking.py       # Booking contract
│   │   └── transport.py     # Transport contract
│   └── consensus.py     # Consensus mechanism (stub)
|
├── modules/             # Service modules implementing business logic
│   ├── __init__.py
│   ├── file_sharing/
│   │   ├── __init__.py
│   │   ├── storage.py       # Off‑chain file storage abstraction
│   │   └── access_control.py# Access control helpers
│   ├── booking/
│   │   ├── __init__.py
│   │   ├── scheduler.py     # Scheduling algorithms
│   │   └── reservations.py  # Reservation management
│   └── transport/
│       ├── __init__.py
│       ├── management.py    # Transport request management
│       └── routing.py       # Route planning helpers
|
├── web/
│   ├── __init__.py
│   ├── app.py           # FastAPI application
│   ├── templates/       # HTML templates (empty placeholder)
│   └── static/          # Static assets (empty placeholder)
|
├── database/
│   ├── __init__.py
│   ├── models.py        # Simple in‑memory data models
│   └── queries.py       # Query abstractions
|
├── utils/
│   ├── __init__.py
│   ├── cryptography.py  # Cryptographic helpers (hashing)
│   ├── validators.py    # Input validation
│   └── helpers.py       # Miscellaneous helpers
|
└── tests/               # Basic unit tests
    ├── __init__.py
    ├── test_blockchain.py
    ├── test_file_sharing.py
    └── test_booking.py
```

## Running the Platform

To launch the web API, install the dependencies and run the server:

```bash
pip install -r requirements.txt
python -m integrated_platform.main serve --host 0.0.0.0 --port 8000
```

The API will expose endpoints for uploading files, creating bookings and
issuing transport requests.  Visit `http://localhost:8000/docs` to view
the OpenAPI specification and interact with the endpoints.

For a quick demonstration without starting the server, execute:

```bash
python -m integrated_platform.main demo
```

This will perform a series of sample operations and print a summary
of the blockchain state.