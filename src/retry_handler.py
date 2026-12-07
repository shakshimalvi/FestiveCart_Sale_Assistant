
# FestiveCart Exponential Backoff Retry

import time

def retry_with_backoff(
    api_function,
    max_retries=3,
    base_delay=1
):

    for attempt in range(max_retries + 1):

        try:

            return api_function()

        except Exception as error:

            # Retry only HTTP 429 errors
            if getattr(error, "status_code", None) != 429:
                raise

            if attempt == max_retries:

                return {
                    "success": False,
                    "message": (
                        "Provider rate limit exceeded. "
                        "Please try again later."
                    )
                }

            delay = base_delay * (2 ** attempt)

            print(
                f"HTTP 429 detected. "
                f"Retrying in {delay} seconds..."
            )

            time.sleep(delay)

if __name__ == "__main__":

    class Mock429Error(Exception):

        status_code = 429

    attempts = {"count": 0}

    def mock_api():

        attempts["count"] += 1

        if attempts["count"] < 3:
            raise Mock429Error("Too Many Requests")

        return {
            "success": True,
            "message": "Mock API request successful."
        }

    print("===== RETRY HANDLER TEST =====")

    result = retry_with_backoff(mock_api)

    print("Final result:", result)
    print("Total attempts:", attempts["count"])