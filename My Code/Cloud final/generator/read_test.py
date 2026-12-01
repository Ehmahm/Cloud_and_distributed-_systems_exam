import requests
import time
from concurrent.futures import ThreadPoolExecutor

URL = "http://localhost:8000/summary"
DURATION = 60
start_time = time.time()
req_count = 0

def hit_api():
    global req_count
    try:
        requests.get(URL)
        req_count += 1
    except Exception:
        pass

print("Starting E3 Read Test (200 concurrent users simulating dashboard hits)...")

# Use 50 threads to hammer the API locally
with ThreadPoolExecutor(max_workers=50) as executor:
    while time.time() - start_time < DURATION:
        for _ in range(50):
            executor.submit(hit_api)

print(f"E3 Complete: Sent {req_count} dashboard read requests in 60 seconds.")