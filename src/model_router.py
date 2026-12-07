
# FestiveCart Model Router

from routing import get_route


def select_model(question):

    route = get_route(question)

    # Rule and tool requests do not need an LLM
    if route["path"] in ["tool", "rule", "cache"]:

        return {
            **route,
            "model": None
        }

    # Large model for complex phone comparisons
    if "compare" in question.lower():

        return {
            **route,
            "model": "nemotron-large (assumed)",
            "path": "large"
        }

    # Small model for other LLM requests
    return {
        **route,
        "model": "nemotron-small (assumed)",
        "path": "small"
    }


if __name__ == "__main__":

    questions = [
        "Where is my order?",
        "How do I return a product?",
        "Compare these two phones for me"
    ]

    print("===== MODEL ROUTER TEST =====")

    for question in questions:
        print("\nQuestion:", question)
        print("Route:", select_model(question))
