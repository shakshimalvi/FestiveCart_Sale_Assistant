
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load traffic dataset
traffic = pd.read_csv(BASE_DIR / "data" / "traffic.csv")

# Calculate total tokens (input + expected output)
traffic["total_tokens"] = (
    traffic["prompt_tokens"] +
    traffic["expected_output_tokens"]
)

# Group requests into 60-second intervals
traffic["minute"] = traffic["arrival_second"] // 60

# Calculate requests and tokens per minute
summary = traffic.groupby("minute").agg(
    requests=("request_id", "count"),
    tokens=("total_tokens", "sum")
).reset_index()

summary["minute"] += 1

print("\n===== TRAFFIC ANALYSIS =====")
print(summary.to_string(index=False))

print("\nTotal requests:", len(traffic))
print("Total guests:", (traffic["user_tier"] == "guest").sum())
print("Total members:", (traffic["user_tier"] == "member").sum())

# Create visualization
fig, axes = plt.subplots(2, 1, figsize=(12, 8))

# Requests per minute
axes[0].bar(summary["minute"], summary["requests"])
axes[0].axhline(
    y=50, linestyle="--", label="RPM Limit (50)"
)
axes[0].set_title("Requests Per Minute")
axes[0].set_xlabel("Minute")
axes[0].set_ylabel("Requests")
axes[0].legend()

# Tokens per minute
axes[1].plot(
    summary["minute"],
    summary["tokens"],
    marker="o"
)
axes[1].axhline(
    y=100000, linestyle="--", label="TPM Limit (100,000)"
)
axes[1].set_title("Tokens Per Minute")
axes[1].set_xlabel("Minute")
axes[1].set_ylabel("Tokens")
axes[1].legend()

plt.tight_layout()

# Save graph
output_path = BASE_DIR / "reports" / "traffic_analysis.png"
output_path.parent.mkdir(parents=True, exist_ok=True)

plt.savefig(output_path, dpi=300)
plt.show()

print("\nGraph saved at:", output_path)
