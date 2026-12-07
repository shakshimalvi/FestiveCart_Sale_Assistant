
# FestiveCart Guest Waiting-Time Protection

GUEST_WAIT_LIMIT = 30


def check_guest_wait(user_type, wait_time):

    if user_type.lower() == "member":
        return "PROCESS"

    if wait_time > GUEST_WAIT_LIMIT:
        return (
            "Our sale traffic is very high right now. "
            "Please try again in a few moments. "
            "Thank you for your patience!"
        )

    return "PROCESS"


if __name__ == "__main__":

    test_cases = [
        ("member", 45),
        ("guest", 20),
        ("guest", 35),
        ("guest", 30)
    ]

    print("===== GUEST WAITING TEST =====")

    for user_type, wait_time in test_cases:

        result = check_guest_wait(user_type, wait_time)

        print(
            f"User: {user_type} | "
            f"Wait: {wait_time}s | "
            f"Result: {result}"
        )
