"""Main entry point for the integrated blockchain platform.

This module can be executed directly to start a FastAPI web server,
or imported for testing and demonstration.  When run as a script
(`python -m integrated_platform.main`), the application starts a
Uvicorn server and exposes API endpoints defined in ``web/app.py``.

Alternatively, the ``run_demo`` function can be used to execute a
simple demonstration of the core services without launching the
web interface.  The demonstration performs sample operations on
the file sharing, booking and transport modules and prints a
summary of recorded transactions.
"""

from __future__ import annotations

import os
import time
from typing import List

try:
    # FastAPI and Uvicorn may not be installed in all environments; they
    # are optional dependencies specified in requirements.txt.  Importing
    # these modules here allows ``main.py`` to be executed even if
    # FastAPI is unavailable.
    from fastapi import FastAPI
    import uvicorn

    # Import the application from the web package
    from .web.app import create_app
except ImportError:
    FastAPI = None  # type: ignore
    uvicorn = None  # type: ignore
    create_app = None  # type: ignore

from .blockchain.blockchain import Blockchain
from .blockchain.smart_contracts.file_sharing import FileSharingContract
from .blockchain.smart_contracts.booking import BookingContract
from .blockchain.smart_contracts.transport import TransportContract


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Launch the FastAPI web server using Uvicorn.

    Raises:
        RuntimeError: if FastAPI or Uvicorn are not installed.
    """
    if FastAPI is None or uvicorn is None or create_app is None:
        raise RuntimeError(
            "FastAPI and Uvicorn are required to run the web server. "
            "Install them via requirements.txt and try again."
        )
    app = create_app()
    print(f"Starting server on {host}:{port}...\n")
    uvicorn.run(app, host=host, port=port)


def run_demo() -> None:
    """Perform a simple demonstration of the platform's core services.

    This function creates a blockchain and associated smart contracts,
    uploads dummy files, creates bookings, and issues transport
    requests.  It prints a summary of the resulting blockchain state.
    """
    blockchain = Blockchain(max_transactions_per_block=5)
    file_contract = FileSharingContract(blockchain)
    booking_contract = BookingContract(blockchain)
    transport_contract = TransportContract(blockchain)

    # Create dummy files in a temporary directory
    demo_dir = os.path.join(os.path.dirname(__file__), "__demo_files__")
    os.makedirs(demo_dir, exist_ok=True)
    for i in range(5):
        path = os.path.join(demo_dir, f"demo_file_{i}.txt")
        with open(path, "w") as f:
            f.write(f"This is demo file {i}\n")
        file_contract.upload_file(path, owner="demo_user", permitted_users=["demo_user2"])

    # Create sample bookings
    for i in range(3):
        booking_id = booking_contract.create_booking(
            service="demo_service",
            user=f"user_{i}",
            time_slot=f"2025-01-0{i+1} 10:00",
        )
        # Confirm even-indexed bookings
        if i % 2 == 0:
            booking_contract.confirm_booking(booking_id, provider="provider_1")

    # Create sample transport requests
    for i in range(3):
        req_id = transport_contract.create_request(
            origin="Point A",
            destination="Point B",
            user=f"user_{i}",
        )
        # Assign and complete last request
        if i == 2:
            transport_contract.assign_vehicle(req_id, driver="driver_1", provider="provider_1")
            transport_contract.complete_transport(req_id, provider="provider_1")

    # Finalise pending transactions
    if blockchain.pending_transactions:
        blockchain.mine_pending_transactions()

    # Print summary
    total_blocks = len(blockchain.chain)
    total_tx = sum(len(b.transactions) for b in blockchain.chain)
    print(f"Demo complete. Blocks: {total_blocks}, Transactions: {total_tx}")


if __name__ == "__main__":
    # If this module is executed directly, run the demo.  To start
    # the web server use ``python -m integrated_platform.main serve``.
    import argparse

    parser = argparse.ArgumentParser(description="Integrated platform runner")
    parser.add_argument(
        "command",
        nargs="?",
        default="demo",
        help="Command to run (demo or serve)",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host for server")
    parser.add_argument("--port", type=int, default=8000, help="Port for server")
    args = parser.parse_args()

    if args.command == "serve":
        run_server(args.host, args.port)
    else:
        run_demo()