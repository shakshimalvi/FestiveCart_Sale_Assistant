from model_router import select_model
from rule_responses import get_response
from mock_tools import (
    get_order_status,
    check_cart_price,
    check_coupon
)
from cost_tracker import calculate_cost
from rate_limiter import RateLimiter
from token_counter import TokenCounter
from retry_handler import retry_with_backoff
from llm_client import generate_response
import time

class Mock429Error(Exception):
    status_code = 429


class InferenceGateway:

    def __init__(self):
        self.rate_limiter = RateLimiter(
            rpm_limit=50,
            tpm_limit=100000
        )
        self.token_counter = TokenCounter()
        self.start_time = time.monotonic()
        self.total_cost = 0

    # Simulated provider call for retry testing
    
    def call_provider(self, question):
        return generate_response(question)

    def process_request(
        self,
        question,
        user_type="guest",
        order_id="ORD1001",
        cart_id="CART001",
        coupon_code="EXPIRED20"
    ):

        print("\nQuestion:", question)

        route = select_model(question)

        # RULE-BASED RESPONSE
        if route["path"] == "rule":

            response = get_response(question)

            print("Source: RULE/CACHE")
            print("Response:", response)
            print("Cost: $0.000000")

            return response

        # MOCK TOOL RESPONSES
        if route["path"] == "tool":

            if route["tool"] == "order_status":
                result = get_order_status(order_id)

            elif route["tool"] == "cart_service":
                result = check_cart_price(cart_id)

            elif route["tool"] == "coupon_service":
                result = check_coupon(coupon_code)

            else:
                result = {"message": "Tool not available."}

            if not result.get("success"):
                response = result.get("message", "Request could not be completed.")
            elif "order_id" in result:
                response = (
                    f"Order ID: {result['order_id']}\n"
                    f"Status: {result['status']}\n"
                    f"Product: {result['product']}\n"
                    f"Expected Delivery: {result['expected_delivery']}"
                )
            elif "original_price" in result:
                response = (
                f"{result['message']}\n"
                f"Original Price: Rs. {result['original_price']:,}\n"
                f"Final Price: Rs. {result['final_price']:,}"
                )

            else:
                response = result["message"]

            print("Source: MOCK TOOL")
            print("Response:",  response)
            print("Cost: $0.000000")
            return response

        # TOKEN ESTIMATION
        estimated_input_tokens = (
            self.token_counter.count_tokens(question)
        )

        estimated_output_tokens = 200

        estimated_tokens = (
            estimated_input_tokens + estimated_output_tokens
        )

        print("Estimated input tokens:", estimated_input_tokens)
        print("Reserved output tokens:", estimated_output_tokens)
        print("Total estimated tokens:", estimated_tokens)

        # RATE LIMIT CHECK
        current_time = time.monotonic() - self.start_time
        allowed = self.rate_limiter.allow_request(
        current_time,
        estimated_tokens
        )
        if not allowed:

            response = (
                "The system is busy because of high sale traffic. "
                "Please try again shortly."
            )

            print("Source: RATE LIMIT")
            print("Response:", response)

            return response

        # MODEL SELECTION
        model = route["model"]

        # RETRY HANDLER
        provider_result = retry_with_backoff(
            lambda: self.call_provider(question),
            max_retries=3,
            base_delay=1
            )
        if not isinstance(provider_result, dict) or "content" not in provider_result:
            print("Source: PROVIDER ERROR")
            print("Response:", provider_result)
            return str(provider_result)

# Extract actual response and token usage
        response = provider_result["content"]

        actual_input_tokens = provider_result.get("input_tokens")
        actual_output_tokens = provider_result.get("output_tokens")

# Use tiktoken if provider usage is unavailable
        if actual_input_tokens is None:
            actual_input_tokens = estimated_input_tokens

        if actual_output_tokens is None:
            actual_output_tokens = self.token_counter.count_tokens(response)

        finish_reason = provider_result.get("finish_reason")

# Calculate cost using actual token counts
        cost = calculate_cost(
            model,
            actual_input_tokens,
            actual_output_tokens
            )

        self.total_cost += cost

        print("Source:", model)
        print("Response:", response)
        print("Actual input tokens:", actual_input_tokens)
        print("Actual output tokens:", actual_output_tokens)
        print("Finish reason:", finish_reason)
        print(f"Cost: ${cost:.6f}")

        return response

        if isinstance(response, dict):

            print("Source: PROVIDER ERROR")
            print("Response:", response)

            return str(response)

        # COST CALCULATION
        output_tokens = self.token_counter.count_tokens(response)

        cost = calculate_cost(
            model,
            estimated_input_tokens,
            output_tokens
        )

        self.total_cost += cost

        print("Source:", model)
        print("Response:", response)
        print("Actual output tokens:", output_tokens)
        print(f"Cost: ${cost:.6f}")

        return response


if __name__ == "__main__":

    gateway = InferenceGateway()

    test_questions = [
        "Where is my order?",
        "How do I return a product?",
        "Is the sale price applicable on my cart?",
        "Why was my coupon rejected?",
        "Compare Samsung Galaxy M15 and Redmi Note 14.",
        "Explain the exchange offer terms"
    ]

    print("===== FESTIVECART INFERENCE GATEWAY =====")

    for question in test_questions:
        gateway.process_request(question)

    print("\n===== FINAL COST SUMMARY =====")
    print(f"Total simulated cost: ${gateway.total_cost:.6f}")
