
import requests
import streamlit as st

API_URL ="https://festivecart-api.onrender.com/chat"

st.set_page_config(
    page_title="FestiveCart Shopping Assistant",
    page_icon="🛒",
    layout="centered"
)

st.title("🛒 FestiveCart Shopping Assistant")
st.caption("Your AI-powered sale-day shopping assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.sidebar.header("Customer Details")

user_type = st.sidebar.selectbox(
    "Customer Type", ["guest", "member"]
)

order_id = st.sidebar.text_input("Order ID", "ORD1001")
cart_id = st.sidebar.text_input("Cart ID", "CART001")
coupon_code = st.sidebar.text_input("Coupon Code", "EXPIRED20")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input(
    "Ask me about your order, returns, coupons or offers..."
)

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Processing your request..."):
            try:
                payload = {
                    "question": question,
                    "user_type": user_type,
                    "order_id": order_id,
                    "cart_id": cart_id,
                    "coupon_code": coupon_code
                }

                result = requests.post(
                    API_URL,
                    json=payload,
                    timeout=30
                )

                result.raise_for_status()
                data = result.json()
                response = data["response"]

                st.write(response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

            except requests.exceptions.RequestException as error:
                st.error(f"API connection error: {error}")
