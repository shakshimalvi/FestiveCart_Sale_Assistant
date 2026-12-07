
import sys
from pathlib import Path

# Add the src folder to Python's import path
SRC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC_DIR))

from fastapi import FastAPI
from pydantic import BaseModel
from inference_gateway import InferenceGateway

app = FastAPI(
    title="FestiveCart Inference Gateway",
    description="Sale-day shopping assistant API",
    version="1.0"
)

gateway = InferenceGateway()


class ChatRequest(BaseModel):
    question: str
    user_type: str = "guest"
    order_id: str = "ORD1001"
    cart_id: str = "CART001"
    coupon_code: str = "EXPIRED20"


class ChatResponse(BaseModel):
    question: str
    response: str
    user_type: str


@app.get("/")
def home():
    return {
        "message": "FestiveCart API is running!",
        "endpoint": "/chat"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    response = gateway.process_request(
        question=request.question,
        user_type=request.user_type,
        order_id=request.order_id,
        cart_id=request.cart_id,
        coupon_code=request.coupon_code
    )

    return ChatResponse(
        question=request.question,
        response=str(response),
        user_type=request.user_type
    )
