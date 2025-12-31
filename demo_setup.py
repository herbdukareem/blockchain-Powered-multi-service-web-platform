#!/usr/bin/env python3
"""Demo setup script - Pre-populate the platform with sample data for demonstration."""

import requests
import time
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:8004"

def print_step(step_num, message):
    """Print a formatted step message."""
    print(f"\n{'='*60}")
    print(f"Step {step_num}: {message}")
    print('='*60)

def create_sample_bookings():
    """Create sample bookings to demonstrate the system."""
    print_step(1, "Creating Sample Bookings")
    
    bookings = [
        {"service": "haircut", "user": "alice", "time_slot": "2024-01-15 10:00"},
        {"service": "massage", "user": "bob", "time_slot": "2024-01-15 14:00"},
        {"service": "consultation", "user": "charlie", "time_slot": "2024-01-16 09:00"},
    ]
    
    booking_ids = []
    for booking in bookings:
        try:
            response = requests.post(f"{BASE_URL}/bookings", json=booking)
            if response.status_code == 200:
                booking_id = response.json()["booking_id"]
                booking_ids.append(booking_id)
                print(f"✓ Created booking {booking_id} for {booking['user']} - {booking['service']}")
            else:
                print(f"✗ Failed to create booking: {response.text}")
        except Exception as e:
            print(f"✗ Error creating booking: {e}")
        time.sleep(0.5)
    
    return booking_ids

def confirm_sample_bookings(booking_ids):
    """Confirm some of the sample bookings."""
    print_step(2, "Confirming Sample Bookings")
    
    if len(booking_ids) > 0:
        # Confirm first booking
        try:
            response = requests.post(
                f"{BASE_URL}/bookings/{booking_ids[0]}/confirm",
                json={"provider": "alice"}
            )
            if response.status_code == 200:
                print(f"✓ Confirmed booking {booking_ids[0]}")
            else:
                print(f"✗ Failed to confirm: {response.text}")
        except Exception as e:
            print(f"✗ Error confirming booking: {e}")

def create_sample_transport():
    """Create sample transport requests."""
    print_step(3, "Creating Sample Transport Requests")
    
    requests_data = [
        {"origin": "Downtown", "destination": "Airport", "user": "alice"},
        {"origin": "Hotel", "destination": "Conference Center", "user": "bob"},
        {"origin": "Home", "destination": "Office", "user": "charlie"},
    ]
    
    request_ids = []
    for req in requests_data:
        try:
            response = requests.post(f"{BASE_URL}/transport/requests", json=req)
            if response.status_code == 200:
                request_id = response.json()["request_id"]
                request_ids.append(request_id)
                print(f"✓ Created transport {request_id}: {req['origin']} → {req['destination']}")
            else:
                print(f"✗ Failed to create transport: {response.text}")
        except Exception as e:
            print(f"✗ Error creating transport: {e}")
        time.sleep(0.5)
    
    return request_ids

def assign_sample_drivers(request_ids):
    """Assign drivers to some transport requests."""
    print_step(4, "Assigning Drivers to Transport Requests")
    
    if len(request_ids) > 0:
        # Assign driver to first request
        try:
            response = requests.post(
                f"{BASE_URL}/transport/{request_ids[0]}/assign",
                json={"driver": "driver_alice", "provider": "RideShare Co"}
            )
            if response.status_code == 200:
                print(f"✓ Assigned driver to {request_ids[0]}")
            else:
                print(f"✗ Failed to assign driver: {response.text}")
        except Exception as e:
            print(f"✗ Error assigning driver: {e}")

def check_blockchain():
    """Check the blockchain status."""
    print_step(5, "Checking Blockchain Status")
    
    try:
        response = requests.get(f"{BASE_URL}/api/blockchain")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Blockchain Status:")
            print(f"  - Total Blocks: {len(data.get('blocks', []))}")
            print(f"  - Chain Valid: {data.get('is_valid', False)}")
            
            # Count transactions
            total_txs = sum(len(block.get('transactions', [])) for block in data.get('blocks', []))
            print(f"  - Total Transactions: {total_txs}")
        else:
            print(f"✗ Failed to get blockchain status: {response.text}")
    except Exception as e:
        print(f"✗ Error checking blockchain: {e}")

def print_demo_summary():
    """Print a summary for the demo."""
    print("\n" + "="*60)
    print("DEMO SETUP COMPLETE!")
    print("="*60)
    print("\nYour platform is now pre-populated with sample data.")
    print("\nNext Steps:")
    print("1. Open http://127.0.0.1:8004 in your browser")
    print("2. Navigate to different pages to see the sample data:")
    print("   - Bookings: See sample bookings")
    print("   - Transport: See sample transport requests")
    print("   - Blockchain: See all transactions recorded")
    print("\n3. Follow DEMO_GUIDE.md or QUICK_DEMO.md for demonstration")
    print("\nDemo Users:")
    print("  - alice (service provider)")
    print("  - bob (customer)")
    print("  - charlie (customer)")
    print("\n" + "="*60)

def main():
    """Run the demo setup."""
    print("\n" + "="*60)
    print("BLOCKCHAIN PLATFORM DEMO SETUP")
    print("="*60)
    print("\nThis script will populate your platform with sample data")
    print("to make the demonstration easier and more impressive.")
    print("\nMake sure the server is running at http://127.0.0.1:8004")
    
    input("\nPress Enter to continue...")
    
    try:
        # Test connection
        print("\nTesting connection to server...")
        response = requests.get(BASE_URL)
        if response.status_code == 200:
            print("✓ Server is running!")
        else:
            print("✗ Server responded with unexpected status")
            return
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        print("\nPlease start the server first:")
        print("  python -m integrated_platform.main serve --host 127.0.0.1 --port 8001")
        return
    
    # Create sample data
    booking_ids = create_sample_bookings()
    confirm_sample_bookings(booking_ids)
    
    request_ids = create_sample_transport()
    assign_sample_drivers(request_ids)
    
    check_blockchain()
    print_demo_summary()

if __name__ == "__main__":
    main()

