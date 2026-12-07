# FestiveCart Rule Responses + Shared Cache

from cache import SharedCache

RULE_RESPONSES = {
    "How do I return a product?": (
        "You can request a return from the My Orders section. "
        "Select your order, choose Return Item, select a reason, "
        "and submit your request. Return eligibility depends on "
        "the product's return policy."
    ),

    "Explain the exchange offer terms": (
        "Exchange offers allow you to exchange an eligible old product "
        "for a discount on a new purchase. The exchange value depends "
        "on the product's condition, model, and eligibility. "
        "Final exchange value is confirmed during checkout."
    )
}

cache = SharedCache()


def get_response(question):

    # 1. Check cache first
    cached_response = cache.get(question)

    if cached_response:
        print("Response source: CACHE")
        return cached_response

    # 2. Find rule-based response
    for prompt, response in RULE_RESPONSES.items():

        if question.strip().lower() == prompt.lower():

            # 3. Save response in cache
            cache.set(question, response)

            print("Response source: RULE")

            return response

    return "Question not supported by rule-based system."


if __name__ == "__main__":

    question = "How do I return a product?"

    print("\n===== FIRST REQUEST =====")
    print(get_response(question))

    print("\n===== SECOND REQUEST =====")
    print(get_response(question))