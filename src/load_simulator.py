
# FestiveCart Sale-Day Load Simulator
# Full replay simulation - NO REAL API CALLS

import pandas as pd
import heapq
from pathlib import Path
import sys

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from model_router import select_model
from rate_limiter import RateLimiter
from cost_tracker import calculate_cost


# Simulation configuration
WORKERS = 5
RPM_LIMIT = 50
TPM_LIMIT = 100000
GUEST_WAIT_LIMIT = 30

SERVICE_TIMES = {
    "tool": 1,
    "rule": 1,
    "cache": 1,
    "small": 2,
    "large": 4
}

BASELINE_COST = 0.49


def percentile(values, p):

    if not values:
        return 0

    return round(pd.Series(values).quantile(p), 2)


def run_simulation():

    # Load traffic and prompts
    traffic = pd.read_csv(BASE_DIR / "data" / "traffic.csv")
    prompts = pd.read_csv(BASE_DIR / "data" / "prompts.csv")

    df = pd.merge(
        traffic,
        prompts,
        on="request_id",
        how="inner"
    )

    df = df.sort_values(
        ["arrival_second", "request_id"]
    ).reset_index(drop=True)

    # Add route and priority
    df["priority"] = df["user_tier"].apply(
        lambda x: 1 if x.lower() == "member" else 2
    )

    df["route"] = df["prompt_text"].apply(
        lambda q: select_model(q)["path"]
    )

    # Rate limiter
    limiter = RateLimiter(
        rpm_limit=RPM_LIMIT,
        tpm_limit=TPM_LIMIT
    )

    # Simulation state
    waiting_queue = []
    active_workers = []
    results = []
    queue_history = []

    shared_cache = set()

    path_counts = {
        "tool": 0,
        "rule": 0,
        "cache": 0,
        "small": 0,
        "large": 0
    }

    arrival_index = 0
    current_time = 0
    sequence = 0

    total_requests = len(df)

    # Cost tracking
    total_cost = 0.0

    # Main virtual-clock loop
    while (
        arrival_index < total_requests
        or waiting_queue
        or active_workers
    ):

        # 1. Complete finished requests
        completed = []

        for worker in active_workers:

            if worker["finish_time"] <= current_time:
                completed.append(worker)

        for worker in completed:

            active_workers.remove(worker)

            request = worker["request"]

            request["status"] = "served"
            request["completion_time"] = current_time

            results.append(request)

        # 2. Add newly arrived requests
        while (
            arrival_index < total_requests
            and df.iloc[arrival_index]["arrival_second"]
            <= current_time
        ):

            row = df.iloc[arrival_index].to_dict()

            heapq.heappush(
                waiting_queue,
                (
                    row["priority"],
                    row["arrival_second"],
                    sequence,
                    row
                )
            )

            sequence += 1
            arrival_index += 1

        # 3. Shed guests waiting more than 30 seconds
        remaining_queue = []

        while waiting_queue:

            item = heapq.heappop(waiting_queue)

            request = item[3]

            wait_time = (
                current_time - request["arrival_second"]
            )

            if (
                request["user_tier"].lower() == "guest"
                and wait_time > GUEST_WAIT_LIMIT
            ):

                request["status"] = "shed"
                request["wait_time"] = wait_time
                request["completion_time"] = current_time

                results.append(request)

            else:
                remaining_queue.append(item)

        for item in remaining_queue:
            heapq.heappush(waiting_queue, item)

        # 4. Record queue depth
        queue_history.append({
            "time": current_time,
            "queue_depth": len(waiting_queue)
        })

        # 5. Dispatch requests to free workers
        while len(active_workers) < WORKERS and waiting_queue:

            selected_index = None
            selected_route = None

            # Search in priority order for an admissible request
            for index, item in enumerate(waiting_queue):

                request = item[3]
                route = request["route"]

                if route in ["small", "large"]:

                    tokens = (
                        request["prompt_tokens"]
                        + request["expected_output_tokens"]
                    )

                    allowed = limiter.allow_request(
                        current_time,
                        tokens
                    )

                    if not allowed:
                        continue

                selected_index = index
                selected_route = route
                break

            # No request can be admitted right now
            if selected_index is None:
                break

            # Remove selected request
            item = waiting_queue.pop(selected_index)
            request = item[3]

            route = selected_route

            # Shared cache for common rule responses
            if route == "rule":

                cache_key = request["prompt_text"].strip().lower()

                if cache_key in shared_cache:
                    route = "cache"
                else:
                    shared_cache.add(cache_key)

            # Record actual route
            request["actual_path"] = route

            # Calculate wait time
            wait_time = (
                current_time - request["arrival_second"]
            )

            request["wait_time"] = wait_time

            # Calculate model cost
            request_cost = 0.0

            if route in ["small", "large"]:

                model = (
                    "nemotron-small (assumed)"
                    if route == "small"
                    else "nemotron-large (assumed)"
                )

                request_cost = calculate_cost(
                    model,
                    int(request["prompt_tokens"]),
                    int(request["expected_output_tokens"])
                )

            total_cost += request_cost

            request["cost"] = request_cost

            path_counts[route] += 1

            # Schedule worker completion
            service_time = SERVICE_TIMES[route]

            active_workers.append({
                "request": request,
                "finish_time": current_time + service_time
            })

        # Advance virtual clock
        current_time += 1

    # 6. Build result dataframe
    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        "request_id"
    ).reset_index(drop=True)

    # 7. Calculate statistics
    served_df = results_df[
        results_df["status"] == "served"
    ]

    shed_df = results_df[
        results_df["status"] == "shed"
    ]

    served_waits = served_df["wait_time"].tolist()

    member_waits = served_df[
        served_df["user_tier"].str.lower() == "member"
    ]["wait_time"].tolist()

    guest_waits = served_df[
        served_df["user_tier"].str.lower() == "guest"
    ]["wait_time"].tolist()

    queued_count = sum(
        1 for wait in served_waits if wait > 0
    ) + len(shed_df)

    savings = (
        (BASELINE_COST - total_cost)
        / BASELINE_COST
        * 100
    )

    # 8. Save reports
    reports_dir = BASE_DIR / "reports"
    reports_dir.mkdir(exist_ok=True)

    results_df.to_csv(
        reports_dir / "load_simulation_results.csv",
        index=False
    )

    pd.DataFrame(queue_history).to_csv(
        reports_dir / "load_queue_history.csv",
        index=False
    )

    # 9. Print final report
    print("\n===== FESTIVECART LOAD SIMULATION =====")

    print("Total requests:", total_requests)
    print("Served requests:", len(served_df))
    print("Shed requests:", len(shed_df))
    print("Requests that experienced waiting:", queued_count)

    print("\n===== WAIT TIME REPORT =====")

    print(
        "Average wait:",
        round(served_df["wait_time"].mean(), 2),
        "seconds"
    )

    print(
        "Overall p95 wait:",
        percentile(served_waits, 0.95),
        "seconds"
    )

    print(
        "Member p95 wait:",
        percentile(member_waits, 0.95),
        "seconds"
    )

    print(
        "Guest p95 wait:",
        percentile(guest_waits, 0.95),
        "seconds"
    )

    print("\n===== ROUTING DISTRIBUTION =====")

    for route, count in path_counts.items():

        share = count / total_requests * 100

        print(
            f"{route.upper()}: {count} requests "
            f"({share:.2f}%)"
        )

    print("\n===== COST REPORT =====")

    print(f"Baseline cost: ${BASELINE_COST:.6f}")
    print(f"Protected cost: ${total_cost:.6f}")
    print(f"Cost savings: {savings:.2f}%")

    print("\n===== QUEUE REPORT =====")

    print(
        "Maximum queue depth:",
        max(
            (item["queue_depth"] for item in queue_history),
            default=0
        )
    )

    print(
        "Final virtual time:",
        current_time,
        "seconds"
    )

    print("\n===== FILES SAVED =====")

    print("reports/load_simulation_results.csv")
    print("reports/load_queue_history.csv")


if __name__ == "__main__":

    run_simulation()
