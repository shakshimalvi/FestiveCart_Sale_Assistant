
# FestiveCart Priority Queue

from queue import PriorityQueue


class CustomerRequest:

    def __init__(self, request_id, user_type, question):
        self.request_id = request_id
        self.user_type = user_type.lower()
        self.question = question

    def get_priority(self):

        if self.user_type == "member":
            return 1

        return 2


class CustomerPriorityQueue:

    def __init__(self):
        self.request_queue = PriorityQueue()

    def add_request(self, request):

        self.request_queue.put(
            (
                request.get_priority(),
                request.request_id,
                request
            )
        )

    def get_next_request(self):

        if self.request_queue.empty():
            return None

        priority, request_id, request = self.request_queue.get()

        return request

    def is_empty(self):
        return self.request_queue.empty()


if __name__ == "__main__":

    request_queue = CustomerPriorityQueue()

    requests = [
        CustomerRequest("REQ001", "guest", "Where is my order?"),
        CustomerRequest("REQ002", "member", "Compare two phones"),
        CustomerRequest("REQ003", "guest", "Return policy"),
        CustomerRequest("REQ004", "member", "Sale price check")
    ]

    for request in requests:
        request_queue.add_request(request)

    print("===== PRIORITY QUEUE TEST =====")

    while not request_queue.is_empty():

        request = request_queue.get_next_request()

        print(
            f"Request: {request.request_id} | "
            f"User: {request.user_type} | "
            f"Priority: {request.get_priority()}"
        )
