import requests
import random
import time

API_URL = "http://localhost:8000/sync"

def generate_batch(size=50):
    records = []
    for _ in range(size):
        record = {
            "child_id": f"SYN-{random.randint(1000000000, 9999999999)}",
            "facility_id": f"F{random.randint(1, 3200):04d}",
            "vaccine_code": random.choice(["BCG", "OPV", "PENTA", "PCV", "ROTA", "IPV", "MCV"])
        }
        records.append(record)
    return records

print("Starting E1 Baseline Test (10 minutes)...")
start_time = time.time()
batch_count = 0

# Loop runs for 600 seconds (10 minutes)
while time.time() - start_time < 600:
    batch = generate_batch(50)
    try:
        response = requests.post(API_URL, json=batch)
        batch_count += 1
        if batch_count % 10 == 0:
            print(f"Sent {batch_count * 50} records so far...")
    except Exception as e:
        print(f"Error: {e}")
    
    # Sleep for 0.5 seconds to simulate a steady load (approx 100 records/sec)
    time.sleep(0.5)

print("E1 Baseline Test Complete!")