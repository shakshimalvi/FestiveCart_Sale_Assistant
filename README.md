# 🛒 FestiveCart – Sale-Day Shopping Assistant

An intelligent e-commerce shopping assistant built with **Python, FastAPI, Streamlit, and NVIDIA Nemotron**. It handles high-volume sale-day traffic using intelligent request routing, RPM/TPM rate limiting, priority queues, caching, mock shopping tools, and cost tracking.

## 🎯 Project Objectives

- Handle high-volume shopping queries during sale events.
- Route requests to rules, tools, cache, or LLMs based on complexity.
- Enforce requests-per-minute (RPM) and tokens-per-minute (TPM) limits.
- Prioritize members over guest users.
- Reduce unnecessary LLM calls and inference costs.
- Monitor latency, queue depth, request paths, and estimated costs.

## 🏗️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| User Interface | Streamlit |
| LLM Provider | NVIDIA API |
| LLM Model | NVIDIA Nemotron 3.5 Lightning 30B |
| Token Counting | tiktoken |
| Data Processing | Pandas |
| Visualization | Matplotlib, Streamlit |
| Queue Management | Python PriorityQueue |
| Rate Limiting | Custom RPM + TPM limiter |
| Environment Variables | python-dotenv |

## 📁 Project Structure

```text
FestiveCart_Sale_Assistant/
│
├── data/
│   ├── traffic.csv
│   ├── prompts.csv
│   └── price_card.csv
│
├── src/
│   ├── api.py
│   ├── inference_gateway.py
│   ├── llm_client.py
│   ├── model_router.py
│   ├── routing.py
│   ├── mock_tools.py
│   ├── cache.py
│   ├── rule_responses.py
│   ├── rate_limiter.py
│   ├── priority_queue.py
│   ├── guest_waiting.py
│   ├── retry_handler.py
│   ├── token_counter.py
│   ├── cost_tracker.py
│   ├── load_simulator.py
│   └── generate_report.py
│
├── dashboard/
│   ├── app.py
│   └── chatbot.py
│
├── reports/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Key Features

### 1. Intelligent Request Routing

Requests are classified into different processing paths:

- **Mock tools:** Order status, cart pricing, and coupon validation.
- **Rule-based responses:** Common questions such as return and exchange policies.
- **Shared cache:** Stores common answers to avoid repeated processing.
- **Small/Large LLM:** Routes general or complex queries to the configured model tier.

### 2. RPM and TPM Rate Limiting

Custom sliding-window rate limiter:

- Maximum 50 requests per minute.
- Maximum 100,000 tokens per minute.
- Removes requests outside the 60-second window.
- Rejects requests that exceed configured limits.

### 3. Priority Queue

Member requests receive higher priority than guest requests during traffic spikes.

### 4. Guest Waiting Management

Guests waiting more than 30 seconds receive a friendly busy/retry response.

### 5. Retry with Exponential Backoff

HTTP 429 errors trigger retries with increasing delays:

- First retry: 1 second.
- Second retry: 2 seconds.
- Third retry: 4 seconds.

### 6. NVIDIA Nemotron Integration

The project uses NVIDIA's OpenAI-compatible API to generate responses for complex shopping queries.

Actual provider token usage is captured when available. Estimated inference cost is calculated using the configured price card.

### 7. Monitoring Dashboard

The Streamlit dashboard displays:

- Total and served requests.
- Average and p95 waiting time.
- Queue depth.
- Request distribution by processing path.
- Cost comparison.
- Guest/member performance.
- Performance alerts.

## 📊 Traffic Simulation Results

The supplied traffic dataset contains 941 requests over 600 seconds.

| Metric | Simulation Result |
|---|---:|
| Total requests | 941 |
| Served requests | 941 |
| Shed requests | 0 |
| Served percentage | 100% |
| Average wait | 0.50 seconds |
| Overall p95 wait | 3 seconds |
| Member p95 wait | 0 seconds |
| Guest p95 wait | 4 seconds |
| Maximum queue depth | 15 |

### Request Distribution

| Processing Path | Requests |
|---|---:|
| Mock tools | 443 |
| Shared cache | 324 |
| Rule-based | 2 |
| Large LLM | 172 |
| Small LLM | 0 |

### Cost Comparison

| Metric | Cost |
|---|---:|
| Baseline cost | $0.49 |
| Protected simulation cost | $0.087755 |
| Estimated savings | 82.09% |

*Note: These are simulation estimates based on the configured assumed price card, not actual provider billing.*

## 🚀 Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/shakshimalvi/FestiveCart_Sale_Assistant.git
cd FestiveCart_Sale_Assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure NVIDIA API key

Create a `.env` file in the project root:

```env
NVIDIA_API_KEY=your_nvidia_api_key
```

Never commit your API key to GitHub.

### 4. Start FastAPI

```bash
python -m uvicorn src.api:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 5. Start Streamlit chatbot

Open another terminal:

```bash
streamlit run dashboard/chatbot.py
```

### 6. Start monitoring dashboard

Open another terminal:

```bash
streamlit run dashboard/app.py
```

## 🔌 API Usage

**Endpoint:** `POST /chat`

Example request:

```json
{
  "question": "Where is my order?",
  "user_type": "member",
  "order_id": "ORD1001",
  "cart_id": "CART001",
  "coupon_code": "EXPIRED20"
}
```

## 🧪 Testing

The project includes tests for:

- RPM and TPM rate limiting.
- Priority queue ordering.
- Guest waiting management.
- Cache and rule-based responses.
- Mock shopping tools.
- HTTP 429 retry handling.
- NVIDIA API connectivity.
- FastAPI and Streamlit integration.
- Full traffic replay simulation.

## 🔒 Security and Limitations

- API credentials are stored in `.env`.
- `.env` should be excluded through `.gitignore`.
- Shopping tools currently use illustrative mock data.
- Product comparisons generated by the LLM require trusted catalogue data for factual verification.
- Simulation costs use assumed rates and do not represent confirmed NVIDIA billing.

## 👩‍💻 Author

**Shakshi Malvi**

B.Tech Computer Science Engineering | AI/ML & GenAI Enthusiast

- GitHub: https://github.com/shakshimalvi
- LinkedIn: https://www.linkedin.com/in/shakshi-malvi/
- Portfolio: https://shakshimalvi.github.io/

---

**Project:** FestiveCart – Sale-Day Shopping Assistant  
**Focus:** LLM Inference Gateway, Rate Limiting, Cost Optimization, and GenAI Integration