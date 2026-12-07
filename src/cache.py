# FestiveCart Shared Response Cache

class SharedCache:

    def __init__(self):
        self.cache = {}

    def get(self, question):
        return self.cache.get(question.strip().lower())

    def set(self, question, response):
        self.cache[question.strip().lower()] = response

    def show_cache(self):
        return self.cache


if __name__ == "__main__":

    cache = SharedCache()

    question = "How do I return a product?"
    response = "You can request a return from My Orders."

    # Store response
    cache.set(question, response)

    # Retrieve response
    saved_response = cache.get(question)

    print("===== CACHE TEST =====")
    print("Question:", question)
    print("Cached response:", saved_response)

    print("\n===== COMPLETE CACHE =====")
    print(cache.show_cache())