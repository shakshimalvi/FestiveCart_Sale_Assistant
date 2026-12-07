
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RESULT_FILE = BASE_DIR / "reports" / "load_simulation_results.csv"

df = pd.read_csv(RESULT_FILE)

BASELINE_COST = 0.49

# Separate served and shed requests
served = df[df["status"] == "served"].copy()
shed = df[df["status"] == "shed"].copy()

# Overall metrics
total = len(df)
served_count = len(served)
shed_count = len(shed)

served_percentage = served_count / total * 100

average_wait = served["wait_time"].mean()
p95_wait = served["wait_time"].quantile(0.95)

# Member and guest metrics
member = served[served["user_tier"] == "member"]
guest = served[served["user_tier"] == "guest"]

member_p95 = (
    member["wait_time"].quantile(0.95)
    if len(member) else 0
)

guest_p95 = (
    guest["wait_time"].quantile(0.95)
    if len(guest) else 0
)

# Cost metrics
protected_cost = served["cost"].sum()

savings = (
    (BASELINE_COST - protected_cost)
    / BASELINE_COST
    * 100
)

# Cost by processing path
model_cost = (
    served.groupby("actual_path")["cost"]
    .sum()
    .reset_index()
)

# Cost by customer tier
tier_cost = (
    served.groupby("user_tier")["cost"]
    .sum()
    .reset_index()
)

# Request count by processing path
path_summary = (
    served["actual_path"]
    .value_counts()
    .rename_axis("processing_path")
    .reset_index(name="requests")
)

# Target checks
checks = {
    "Served requests >= 90%": served_percentage >= 90,
    "Member p95 wait <= 20 seconds": member_p95 <= 20,
    "Cost savings >= 50%": savings >= 50,
    "No shed requests": shed_count == 0
}

# Alerts
alerts = []

if served_percentage < 90:
    alerts.append("ALERT: Served request percentage is below 90%.")

if member_p95 > 20:
    alerts.append("ALERT: Member p95 wait exceeds 20 seconds.")

if savings < 50:
    alerts.append("ALERT: Cost savings are below 50%.")

if shed_count > 0:
    alerts.append(f"ALERT: {shed_count} requests were shed.")

if not alerts:
    alerts.append("No performance alerts. All configured targets passed.")

# Print report
print("\n===== FESTIVECART PERFORMANCE REPORT =====")

print("Total requests:", total)
print("Served requests:", served_count)
print("Shed requests:", shed_count)

print(f"Served percentage: {served_percentage:.2f}%")
print(f"Average wait: {average_wait:.2f} seconds")
print(f"Overall p95 wait: {p95_wait:.2f} seconds")

print(f"Member p95 wait: {member_p95:.2f} seconds")
print(f"Guest p95 wait: {guest_p95:.2f} seconds")

print("\n===== COST BY PROCESSING PATH =====")
print(model_cost.to_string(index=False))

print("\n===== COST BY CUSTOMER TIER =====")
print(tier_cost.to_string(index=False))

print("\n===== REQUESTS BY PATH =====")
print(path_summary.to_string(index=False))

print("\n===== TARGET VALIDATION =====")

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {name}")

print("\n===== PERFORMANCE ALERTS =====")

for alert in alerts:
    print(alert)

# Save detailed reports
model_cost.to_csv(
    BASE_DIR / "reports" / "cost_by_model.csv",
    index=False
)

tier_cost.to_csv(
    BASE_DIR / "reports" / "cost_by_tier.csv",
    index=False
)

path_summary.to_csv(
    BASE_DIR / "reports" / "path_summary.csv",
    index=False
)

print("\nDetailed reports saved in the reports folder.")
