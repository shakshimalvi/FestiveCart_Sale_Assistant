
# FestiveCart Inference Cost Tracker

import pandas as pd

PRICE_FILE = "data/price_card.csv"

def load_prices():
    df = pd.read_csv(PRICE_FILE)
    return df.set_index("model").to_dict("index")


def calculate_cost(model, input_tokens, output_tokens):
    prices = load_prices()

    if model not in prices:
        raise ValueError(f"Unknown model: {model}")

    input_cost = (
        input_tokens
        * prices[model]["input_usd_per_million_tokens"]
        / 1_000_000
    )

    output_cost = (
        output_tokens
        * prices[model]["output_usd_per_million_tokens"]
        / 1_000_000
    )

    return input_cost + output_cost


if __name__ == "__main__":

    model = "nemotron-small (assumed)"
    input_tokens = 1000
    output_tokens = 500

    cost = calculate_cost(model, input_tokens, output_tokens)

    print("===== COST TEST =====")
    print("Model:", model)
    print("Input tokens:", input_tokens)
    print("Output tokens:", output_tokens)
    print(f"Total cost: ${cost:.6f}")
