# Safar Travel - Testing & Validation Guide

## 🧪 Testing Strategy

This guide helps you validate all components of the Safar Travel chatbot.

## 1. Component Testing

### Test Individual Tools

Create a test script `test_tools.py`:

```python
"""Test individual tools without the full agent"""
import os
from dotenv import load_dotenv
from src.tools import ToolManager

load_dotenv()

# Initialize tool manager
tools = ToolManager()

# Test 1: Web Search
print("=" * 60)
print("TEST 1: Web Search")
print("=" * 60)
result = tools.execute_tool("web_search", {"query": "Isfahan attractions"})
print(f"Success: {result['success']}")
print(f"Answer: {result.get('answer', 'N/A')[:200]}")
print()

# Test 2: RAG System
print("=" * 60)
print("TEST 2: Knowledge Base Search")
print("=" * 60)
result = tools.execute_tool("search_knowledge_base", {"query": "cancellation policy"})
print(f"Success: {result['success']}")
if result['success'] and result['count'] > 0:
    print(f"Found: {result['count']} documents")
    print(f"Top result: {result['results'][0]['content'][:200]}")
print()

# Test 3: Ticket Booking
print("=" * 60)
print("TEST 3: Book Ticket")
print("=" * 60)
result = tools.execute_tool("book_ticket", {
    "origin": "Tehran",
    "destination": "Isfahan",
    "travel_date": "2024-12-25",
    "passenger_name": "Test User",
    "national_id": "1234567890",
    "phone": "09121234567"
})
print(f"Success: {result['success']}")
if result['success']:
    ticket = result['ticket']
    print(f"Ticket ID: {ticket['ticket_id']}")
    print(f"Route: {ticket['origin']} → {ticket['destination']}")
    print(f"Price: {ticket['price']} IRR")
print()

# Test 4: Get Ticket Info
if result['success']:
    ticket_id = result['ticket']['ticket_id']
    print("=" * 60)
    print("TEST 4: Get Ticket Information")
    print("=" * 60)
    result = tools.execute_tool("get_ticket_info", {"ticket_id": ticket_id})
    print(f"Success: {result['success']}")
    if result['success']:
        ticket = result['ticket']
        print(f"Status: {ticket['status']}")
        print(f"Passenger: {ticket['passenger_name']}")
    print()

# Test 5: Cancel Ticket
if result['success']:
    print("=" * 60)
    print("TEST 5: Cancel Ticket")
    print("=" * 60)
    result = tools.execute_tool("cancel_ticket", {"ticket_id": ticket_id})
    print(f"Success: {result['success']}")
    if result['success']:
        print(f"Refund: {result['refund_amount']} IRR ({result['refund_percentage']}%)")
```

Run the test:
```bash
python test_tools.py
```

## 2. Agent Testing

### Test Conversation Flow

Create `test_agent.py`:

```python
"""Test the agent conversation capabilities"""
import os
from dotenv import load_dotenv
from src.manager import SafarAgent

load_dotenv()

def test_conversation(agent, messages):
    """Test a conversation sequence"""
    print("\n" + "=" * 60)
    for i, message in enumerate(messages, 1):
        print(f"\n[Message {i}]")
        print(f"User: {message}")
        response = agent.process_message(message)
        print(f"Agent: {response[:300]}...")
    print("=" * 60)

# Initialize agent
agent = SafarAgent()

# Test 1: English Booking
print("\n🧪 TEST 1: English Booking Flow")
test_conversation(agent, [
    "Hi, I want to book a ticket",
    "From Tehran to Isfahan",
    "Tomorrow",
    "Ali Mohammadi",
    "1234567890",
    "09121234567"
])

# Reset for next test
agent.reset_conversation()

# Test 2: Persian Travel Inquiry
print("\n🧪 TEST 2: Persian Travel Inquiry")
test_conversation(agent, [
    "سلام، میخوام برم سفر",
    "جای قشنگی پیشنهاد میدی؟",
    "طبیعت و کوهنوردی"
])

# Reset for next test  
agent.reset_conversation()

# Test 3: Policy Question
print("\n🧪 TEST 3: Policy Question")
test_conversation(agent, [
    "What's your cancellation policy?"
])

print("\n✅ All tests completed!")
```

## 3. Bilingual Testing

### Persian Language Test Cases

```python
test_cases_persian = [
    # Booking
    "میخوام بلیط شیراز بگیرم",
    "از تهران، فردا",
    
    # Information
    "سیاست استرداد وجه چیه؟",
    "چند کیلو بار مجاز داریم؟",
    
    # Recommendation
    "بهترین جا برای سفر بهاری کجاست؟",
    "جاهای دیدنی اصفهان کدومه؟",
    
    # Cancellation
    "میخوام بلیطم رو کنسل کنم",
]
```

### English Language Test Cases

```python
test_cases_english = [
    # Booking
    "I want to book a flight to Mashhad",
    "From Tehran, next Monday",
    
    # Information
    "What are your baggage allowances?",
    "Can I change my ticket date?",
    
    # Recommendation  
    "What's the best time to visit Shiraz?",
    "Tell me about Isfahan attractions",
    
    # Cancellation
    "I need to cancel my booking",
]
```

## 4. Edge Cases & Error Handling

### Test Error Scenarios

```python
"""Test error handling"""

# Invalid city names
agent.process_message("Book ticket from London to Paris")
# Expected: Error about invalid cities

# Invalid date format
agent.process_message("Book for 25/12/2024")
# Expected: Request for correct format

# Past date
agent.process_message("Book ticket for yesterday")
# Expected: Error about past dates

# Invalid ticket ID
agent.process_message("Show me ticket ABC-123")
# Expected: Ticket not found error

# Incomplete information
agent.process_message("Book ticket to Shiraz")
# Expected: Request for missing information
```

## 5. Performance Testing

### Measure Response Times

```python
"""Measure agent performance"""
import time

def measure_performance(agent, message, iterations=3):
    times = []
    for _ in range(iterations):
        start = time.time()
        agent.process_message(message)
        elapsed = time.time() - start
        times.append(elapsed)
        agent.reset_conversation()
    
    avg_time = sum(times) / len(times)
    print(f"Average response time: {avg_time:.2f}s")
    return avg_time

# Test different message types
agent = SafarAgent()

print("Simple greeting:")
measure_performance(agent, "Hello")

print("\nComplex booking:")
measure_performance(agent, "Book ticket Tehran to Isfahan tomorrow for Ali Mohammadi, national ID 1234567890, phone 09121234567")

print("\nWeb search query:")
measure_performance(agent, "What are the top attractions in Shiraz?")
```

## 6. Conversation Quality Tests

### Natural Flow Validation

Rate conversations on:
1. **Naturalness** (1-5): Does it feel like talking to a human?
2. **Accuracy** (1-5): Are responses factually correct?
3. **Completeness** (1-5): Does it gather all necessary information?
4. **Efficiency** (1-5): Does it avoid unnecessary questions?
5. **Error Handling** (1-5): How well does it handle mistakes?

### Sample Evaluation Form

```python
evaluation_criteria = {
    "conversation_id": "TEST-001",
    "scenario": "Ticket booking in Persian",
    "ratings": {
        "naturalness": 4,
        "accuracy": 5,
        "completeness": 5,
        "efficiency": 4,
        "error_handling": 4
    },
    "notes": "Good flow, could be more concise",
    "total_score": 22  # out of 25
}
```

## 7. Integration Testing

### Full Stack Test

```python
"""Test complete system integration"""

def full_system_test():
    print("Starting Full System Test...")
    
    # 1. Initialize all components
    print("✓ Initializing components...")
    from src.manager import SafarAgent
    agent = SafarAgent()
    
    # 2. Test web search
    print("✓ Testing web search integration...")
    response = agent.process_message("What's the weather in Tehran?")
    assert "weather" in response.lower() or "tehran" in response.lower()
    
    # 3. Test RAG system
    print("✓ Testing knowledge base...")
    agent.reset_conversation()
    response = agent.process_message("What's your cancellation policy?")
    assert "refund" in response.lower() or "cancel" in response.lower()
    
    # 4. Test ticket booking flow
    print("✓ Testing booking system...")
    agent.reset_conversation()
    messages = [
        "Book ticket to Isfahan",
        "From Tehran",
        "2024-12-25",
        "Test User",
        "1234567890",
        "09121234567"
    ]
    for msg in messages:
        response = agent.process_message(msg)
    assert "TCK-" in response  # Ticket ID should be in response
    
    print("✅ All integration tests passed!")

full_system_test()
```

## 8. User Acceptance Testing (UAT)

### UAT Scenarios

#### Scenario 1: New Customer Booking
```
User Goal: Book first ticket
Steps:
1. Greet and explain what you want
2. Provide travel details step by step
3. Confirm booking
4. Save ticket information

Expected: Smooth process, clear instructions, confirmation received
```

#### Scenario 2: Experienced Customer
```
User Goal: Quick booking with all details upfront
Steps:
1. Provide all booking info in one message
2. Confirm and book

Expected: Agent recognizes complete info and books immediately
```

#### Scenario 3: Uncertain Traveler
```
User Goal: Get recommendations before booking
Steps:
1. Ask for travel suggestions
2. Discuss options
3. Decide and book

Expected: Helpful recommendations, smooth transition to booking
```

#### Scenario 4: Cancellation Request
```
User Goal: Cancel ticket and understand refund
Steps:
1. Request cancellation
2. Get refund calculation
3. Confirm cancellation

Expected: Clear refund policy explanation, polite handling
```

## 9. Automated Testing Suite

Create `tests/test_suite.py`:

```python
"""Automated test suite"""
import pytest
from src.manager import SafarAgent
from src.tools import ToolManager

class TestSafarTravel:
    
    @pytest.fixture
    def agent(self):
        return SafarAgent()
    
    @pytest.fixture
    def tools(self):
        return ToolManager()
    
    def test_agent_initialization(self, agent):
        assert agent is not None
        assert len(agent.conversation_history) == 0
    
    def test_web_search(self, tools):
        result = tools.execute_tool("web_search", {"query": "test"})
        assert result['success'] == True
    
    def test_ticket_booking_validation(self, tools):
        # Test invalid city
        result = tools.execute_tool("book_ticket", {
            "origin": "InvalidCity",
            "destination": "Isfahan",
            "travel_date": "2024-12-25",
            "passenger_name": "Test",
            "national_id": "1234567890",
            "phone": "09121234567"
        })
        assert result['success'] == False
    
    def test_conversation_flow(self, agent):
        response = agent.process_message("Hello")
        assert len(response) > 0
        assert len(agent.conversation_history) == 2  # user + assistant

# Run tests
# pytest tests/test_suite.py -v
```

## 10. Performance Benchmarks

### Expected Performance

| Operation | Expected Time | Status |
|-----------|--------------|--------|
| Simple greeting | < 2s | ✅ |
| Web search query | < 5s | ✅ |
| Knowledge base search | < 1s | ✅ |
| Ticket booking | < 3s | ✅ |
| Complex multi-turn | < 10s | ✅ |

### Load Testing

```python
"""Simple load test"""
import concurrent.futures
import time

def simulate_user(user_id):
    agent = SafarAgent()
    start = time.time()
    agent.process_message(f"Hello, I'm user {user_id}")
    elapsed = time.time() - start
    return elapsed

# Simulate 10 concurrent users
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(simulate_user, i) for i in range(10)]
    results = [f.result() for f in futures]

print(f"Average time: {sum(results)/len(results):.2f}s")
print(f"Max time: {max(results):.2f}s")
```

## 11. Debugging Tips

### Enable Verbose Logging

Add to `chainlit_app.py`:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Inspect Tool Calls

Add print statements in `manager.py`:

```python
def _execute_tools(self, tool_calls):
    for tool_call in tool_calls:
        print(f"DEBUG: Tool={tool_call.function.name}")
        print(f"DEBUG: Args={tool_call.function.arguments}")
        # ... rest of code
```

### Monitor Conversation State

```python
# Add to chainlit_app.py
@cl.on_message
async def main(message: cl.Message):
    agent = cl.user_session.get("agent")
    
    # Debug info
    print(f"Conversation length: {len(agent.conversation_history)}")
    print(f"Last 3 messages: {agent.conversation_history[-3:]}")
    
    # ... rest of code
```

## 12. Checklist

Before deployment, verify:

- [ ] All API keys configured
- [ ] Web search working (or mock mode acknowledged)
- [ ] RAG system initialized with knowledge base
- [ ] Ticket booking/cancellation working
- [ ] Bilingual conversations smooth
- [ ] Error messages helpful and clear
- [ ] Date parsing accurate
- [ ] Refund calculations correct
- [ ] No exposed secrets in code
- [ ] Logging configured appropriately

## 13. Known Issues & Limitations

1. **In-Memory Storage**: Data lost on restart
2. **No Authentication**: Anyone can access
3. **Mock Search**: Without Tavily API key, uses predefined responses
4. **Rate Limits**: API rate limits may affect performance
5. **Date Parsing**: May struggle with complex relative dates

## 14. Troubleshooting Common Issues

### Issue: "Tool execution failed"
**Solution**: Check API keys and internet connection

### Issue: Agent repeats questions
**Solution**: Review system prompt, adjust conversation flow guidance

### Issue: Wrong language detection
**Solution**: User should use more language-specific words in first message

### Issue: Booking fails
**Solution**: Verify date format (YYYY-MM-DD) and all required fields

---

**Good luck testing! 🧪**