
import pandas as pd
import matplotlib.pyplot as plt
from collections import deque
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Load traffic
traffic = pd.read_csv(BASE_DIR / "data" / "traffic.csv")
traffic = traffic.sort_values(
    ["arrival_second", "request_id"]
).reset_index(drop=True)

RPM_LIMIT = 50
WINDOW_SECONDS = 60

# Sliding window stores previous LLM service times
window = deque()

results = []
previous_service_time = 0

# FIFO processing
for _, request in traffic.iterrows():

    arrival = float(request["arrival_second"])

    # Earliest possible service time
    service_time = max(arrival, previous_service_time)

    # Remove requests outside the 60-second window
    while window and service_time - window[0] >= WINDOW_SECONDS:
        window.popleft()

    # Wait until the RPM limit has room
    if len(window) >= RPM_LIMIT:
        service_time = window[0] + WINDOW_SECONDS

        while window and service_time - window[0] >= WINDOW_SECONDS:
            window.popleft()

    # Record this LLM call
    window.append(service_time)
    previous_service_time = service_time

    wait_time = service_time - arrival

    results.append({
        "request_id": request["request_id"],
        "arrival_second": arrival,
        "service_time": service_time,
        "user_tier": request["user_tier"],
        "wait_time": wait_time
    })

# Results dataframe
result_df = pd.DataFrame(results)

# Queue depth at each second
end_time = int(result_df["service_time"].max()) + 1

queue_data = []

for second in range(end_time + 1):

    arrived = (result_df["arrival_second"] <= second).sum()

    started = (result_df["service_time"] <= second).sum()

    queue_depth = arrived - started

    queue_data.append({
        "second": second,
        "queue_depth": queue_depth
    })

queue_df = pd.DataFrame(queue_data)

# Performance metrics
total_requests = len(result_df)
avg_wait = result_df["wait_time"].mean()
p95_wait = result_df["wait_time"].quantile(0.95)
max_wait = result_df["wait_time"].max()
max_queue = queue_df["queue_depth"].max()

print("\n===== FIFO SIMULATION RESULTS =====")
print("Total requests:", total_requests)
print("Served requests:", total_requests)
print("Maximum queue depth:", max_queue)
print("Average wait:", round(avg_wait, 2), "seconds")
print("P95 wait:", round(p95_wait, 2), "seconds")
print("Maximum wait:", round(max_wait, 2), "seconds")
print("Last service time:", round(result_df["service_time"].max(), 2))

# Save simulation results
result_df.to_csv(
    BASE_DIR / "reports" / "fifo_results.csv",
    index=False
)

queue_df.to_csv(
    BASE_DIR / "reports" / "fifo_queue_depth.csv",
    index=False
)

# Plot queue depth
plt.figure(figsize=(12, 5))

plt.plot(
    queue_df["second"],
    queue_df["queue_depth"]
)

plt.title("FIFO Queue Depth Over Time")
plt.xlabel("Simulation Time (seconds)")
plt.ylabel("Waiting Requests")
plt.grid(True)

plt.tight_layout()

plt.savefig(
    BASE_DIR / "reports" / "fifo_queue.png",
    dpi=300
)

plt.show()

print("\nFIFO simulation files saved successfully!")
