
ROUTING_TABLE = {

    "Where is my order?": {
        "path": "tool",
        "tool": "order_status",
        "shared_cache": False
    },

    "How do I return a product?": {
        "path": "rule",
        "tool": None,
        "shared_cache": True
    },

    "Is the sale price applicable on my cart?": {
        "path": "tool",
        "tool": "cart_service",
        "shared_cache": False
    },

    "Why was my coupon rejected?": {
        "path": "tool",
        "tool": "coupon_service",
        "shared_cache": False
    },

    "Compare these two phones for me": {
        "path": "llm",
        "tool": None,
        "shared_cache": False
    },

    "Explain the exchange offer terms": {
        "path": "rule",
        "tool": None,
        "shared_cache": True
    }
}


def get_route(question):

    question = question.strip().lower()

    for prompt, config in ROUTING_TABLE.items():

        if question == prompt.lower():
            return config

    return {
        "path": "llm",
        "tool": None,
        "shared_cache": False
    }
