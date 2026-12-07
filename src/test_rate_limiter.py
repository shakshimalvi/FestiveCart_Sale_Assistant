from rate_limiter import RateLimiter

limiter = RateLimiter(rpm_limit=50, tpm_limit=1000)

print("===== TPM LIMITER TEST =====")

print("Request 1:", limiter.allow_request(0, 400))
print("Request 2:", limiter.allow_request(1, 400))

# This request would exceed 1000 tokens
print("Request 3:", limiter.allow_request(2, 300))

# This request fits within the remaining token limit
print("Request 4:", limiter.allow_request(3, 200))

print("===== TEST COMPLETED =====")