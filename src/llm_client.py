
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# Load API key from project root .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("NVIDIA_API_KEY")

if not API_KEY:
    raise ValueError(
        "NVIDIA_API_KEY not found. Check your project's .env file."
    )

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=API_KEY,
    timeout=60.0
)

MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"


def generate_response(question):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are FestiveCart's helpful shopping assistant. "
                    "Answer clearly, politely and accurately. "
                    "Do not invent order or payment information."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0.6,
        max_tokens=2048,
        stream=False,
        extra_body={
            "chat_template_kwargs": {
                "enable_thinking": False
            }
        }
    )

    message = response.choices[0].message
    answer = message.content

    if not answer:
        raise ValueError("NVIDIA returned an empty response.")

    usage = response.usage

    return {
    "content": answer,
    "input_tokens": usage.prompt_tokens if usage else None,
    "output_tokens": usage.completion_tokens if usage else None,
    "finish_reason": response.choices[0].finish_reason
     }


if __name__ == "__main__":

    print("================================")
    print(" FESTIVECART NVIDIA API TEST")
    print("================================")

    question = "Compare Samsung Galaxy M15 and Redmi Note 14."

    print("\nSending question to NVIDIA...")
    print("Question:", question)

    try:
        answer = generate_response(question)

        print("\n========== AI RESPONSE ==========")
        print(answer["content"])
        print("Actual input tokens:", answer["input_tokens"])
        print("Actual output tokens:", answer["output_tokens"])
        print("Finish reason:", answer["finish_reason"])
        print("=================================")

    except Exception as error:
        print("\n========== API ERROR ===========")
        print(type(os.error).__name__)
        print(str(error))
        print("================================")
