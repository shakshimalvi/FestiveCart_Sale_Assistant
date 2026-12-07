
import pandas as pd

from pathlib import Path
import sys

# Allow importing project modules
sys.path.insert(0, str(Path(__file__).resolve().parent))

from model_router import select_model


# Load both datasets
traffic = pd.read_csv("data/traffic.csv")
prompts = pd.read_csv("data/prompts.csv")

# Merge using request_id
df = pd.merge(
    traffic,
    prompts,
    on="request_id",
    how="inner"
)

# Assign processing priority
df["priority"] = df["user_tier"].apply(
    lambda tier: 1 if tier.lower() == "member" else 2
)

# Assign routing path
def classify_request(question):
    route = select_model(question)

    if route["path"] == "tool":
        return "tool"

    if route["path"] == "rule":
        return "rule"

    return route["path"]


df["route"] = df["prompt_text"].apply(classify_request)

# Display results
print("===== MERGED TRAFFIC DATA =====")

print("Total traffic requests:", len(traffic))
print("Total prompt records:", len(prompts))
print("Merged requests:", len(df))

print("\n===== ROUTING DISTRIBUTION =====")
print(df["route"].value_counts())

print("\n===== USER TIER DISTRIBUTION =====")
print(df["user_tier"].value_counts())

print("\n===== FIRST 10 MERGED REQUESTS =====")
print(
    df[
        [
            "request_id",
            "arrival_second",
            "user_tier",
            "prompt_text",
            "route",
            "priority"
        ]
    ].head(10).to_string(index=False)
)

# Save merged data
df.to_csv("reports/merged_traffic.csv", index=False)

print("\nMerged dataset saved to reports/merged_traffic.csv")
