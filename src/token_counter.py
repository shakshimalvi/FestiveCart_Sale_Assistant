
import tiktoken


class TokenCounter:
    def __init__(self):
        # Load the tokenizer
        self.encoder = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text):
        # Convert text into tokens and count them
        tokens = self.encoder.encode(text)
        return len(tokens)


if __name__ == "__main__":

    counter = TokenCounter()

    sample_prompt = (
        "Compare these two phones for me. "
        "Explain their camera, battery, performance "
        "and value for money."
    )

    token_count = counter.count_tokens(sample_prompt)

    print("===== TOKEN COUNTER TEST =====")
    print("Prompt:", sample_prompt)
    print("Estimated input tokens:", token_count)
