
from collections import deque


class RateLimiter:

    def __init__(self, rpm_limit=50, tpm_limit=100000):
        self.rpm_limit = rpm_limit
        self.tpm_limit = tpm_limit

        # Store timestamp and token count
        self.requests = deque()

    def allow_request(self, current_time, token_count):

        # Remove requests older than 60 seconds
        while (
            self.requests
            and current_time - self.requests[0][0] >= 60
        ):
            self.requests.popleft()

        current_rpm = len(self.requests)

        current_tpm = sum(
            tokens for timestamp, tokens in self.requests
        )

        # Check RPM limit
        if current_rpm >= self.rpm_limit:
            return False

        # Check TPM limit
        if current_tpm + token_count > self.tpm_limit:
            return False

        # Record accepted request
        self.requests.append((current_time, token_count))

        return True
