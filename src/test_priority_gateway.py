
from priority_queue import (
    CustomerRequest,
    CustomerPriorityQueue
)

from inference_gateway import InferenceGateway
from guest_waiting import check_guest_wait


request_queue = CustomerPriorityQueue()
gateway = InferenceGateway()

requests = [
    CustomerRequest("REQ001", "guest", "Where is my order?"),
    CustomerRequest("REQ002", "member", "How do I return a product?"),
    CustomerRequest("REQ003", "guest", "Why was my coupon rejected?"),
    CustomerRequest("REQ004", "member", "Explain the exchange offer terms")
]

# Add requests to priority queue
for request in requests:
    request_queue.add_request(request)

print("===== PRIORITY GATEWAY + GUEST WAITING TEST =====")

# Simulated waiting times for testing
waiting_times = {
    "REQ001": 35,
    "REQ002": 45,
    "REQ003": 20,
    "REQ004": 10
}

while not request_queue.is_empty():

    request = request_queue.get_next_request()

    wait_time = waiting_times[request.request_id]

    print("\nRequest ID:", request.request_id)
    print("User Type:", request.user_type)
    print("Waiting Time:", wait_time, "seconds")

    waiting_result = check_guest_wait(
        request.user_type,
        wait_time
    )

    if waiting_result != "PROCESS":

        print("Source: GUEST WAITING PROTECTION")
        print("Response:", waiting_result)
        continue

    gateway.process_request(
        request.question,
        user_type=request.user_type
    )
