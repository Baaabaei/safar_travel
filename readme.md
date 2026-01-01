# Safar Travel - AI Customer Service Chatbot 🌍

A sophisticated AI-powered customer service chatbot for Iranian domestic travel ticket booking, built with advanced prompt engineering, LLM orchestration, and natural language processing.

## 🎯 Features

### Core Services
- **🎫 Ticket Booking**: Complete reservation process for Iranian domestic travel
- **❌ Ticket Cancellation**: Cancel bookings with automatic refund calculations
- **ℹ️ Ticket Information**: Retrieve detailed booking information
- **🗺️ Travel Recommendations**: AI-powered destination suggestions using real-time web search

### Key Capabilities
- **Bilingual Support**: Seamless Persian/English with automatic language detection
- **Intelligent Tool Selection**: LLM-based function calling without keyword detection
- **Context-Aware**: Maintains conversation state for natural interactions
- **Real-Time Information**: Web search integration for current travel data
- **Company Knowledge**: RAG system with ChromaDB for policy information

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           Chainlit UI (Web Interface)           │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│      Agent Manager (Groq LLM Orchestration)     │
│  - Conversation Management                      │
│  - Function Calling                             │
│  - Context Handling                             │
└────────────────┬────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
┌───────▼────────┐ ┌─────▼──────────┐
│  Tool Manager  │ │  Prompt Engine │
└───────┬────────┘ └────────────────┘
        │
   ┌────┴────┬──────────┬──────────────┐
   │         │          │              │
┌──▼──┐  ┌──▼───┐  ┌───▼────┐  ┌──────▼──────┐
│ Web │  │ RAG  │  │ Ticket │  │   Ticket    │
│ Search│  │System│  │ Book  │  │  Info/Cancel│
└─────┘  └──────┘  └────────┘  └─────────────┘
```

## 📁 Project Structure

```
safar-travel/
├── chainlit_app.py          # Main Chainlit application
├── prompts.py               # System prompts and templates
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── run.py                  # Startup script
├── README.md               # This file
│
├── src/
│   ├── __init__.py         # Package initialization
│   ├── manager.py          # Agent orchestration
│   └── tools.py            # Tool implementations
│
└── data/                   # Knowledge base (text files)
    └── sample_info.txt     # Sample company information
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.9 or higher
- Groq API key (required)
- Tavily API key (optional, uses mock data if not provided)

### 2. Installation

```bash
# Clone or download the project
cd safar-travel

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Required:
GROQ_API_KEY=your_groq_api_key_here

# Optional (will use mock data if not set):
TAVILY_API_KEY=your_tavily_api_key_here
```

**Get API Keys:**
- Groq: https://console.groq.com/
- Tavily: https://tavily.com/

### 4. Run the Application

```bash
# Simple method
python run.py

# Or directly with Chainlit
chainlit run chainlit_app.py -w
```

The application will start at: **http://localhost:8000**

## 💬 Usage Examples

### Example 1: Book a Ticket (English)

**User**: "I want to book a ticket to Shiraz for tomorrow"

**Agent**: 
- Confirms destination and date
- Asks for origin city
- Collects passenger information (name, national ID, phone)
- Confirms all details
- Books ticket and provides confirmation

### Example 2: Travel Recommendation (Persian)

**User**: "میخوام برم یه جای خوب، پیشنهاد میدی؟"

**Agent**:
- Asks about preferences (historical/nature, season, duration)
- Uses web search for current information
- Provides personalized recommendations with details
- Offers booking assistance

### Example 3: Cancel Ticket

**User**: "I need to cancel ticket TCK-10001"

**Agent**:
- Retrieves ticket information
- Calculates refund based on cancellation policy
- Explains refund amount and percentage
- Confirms cancellation intent
- Processes cancellation

## 🛠️ Technical Details

### LLM Model
- **Model**: Llama 3.3 70B (via Groq)
- **API**: Groq Cloud API
- **Function Calling**: Native support for tool selection

### Tools

#### 1. Web Search (Tavily)
```python
# Search for travel information
web_search(query="Isfahan attractions spring")
```

#### 2. RAG System (ChromaDB)
```python
# Search company knowledge base
search_knowledge_base(query="cancellation policy")
```

#### 3. Ticket Management API
```python
# Book ticket
book_ticket(
    origin="Tehran",
    destination="Isfahan", 
    travel_date="2024-12-25",
    passenger_name="Ali Mohammadi",
    national_id="1234567890",
    phone="09121234567"
)

# Get ticket info
get_ticket_info(ticket_id="TCK-10001")

# Cancel ticket
cancel_ticket(ticket_id="TCK-10001")
```

### Prompt Engineering Highlights

- **Dynamic Date Injection**: Current date/time automatically inserted
- **Few-Shot Learning**: High-quality conversation examples
- **Bilingual Context**: Language-specific instructions and examples
- **Tool Descriptions**: Detailed specifications for function calling
- **Conversation Flow**: Step-by-step guidance for each service type
- **Error Handling**: Graceful degradation with helpful messages

## 📊 Data Models

### Ticket Structure
```json
{
  "ticket_id": "TCK-10001",
  "origin": "Tehran",
  "destination": "Isfahan",
  "travel_date": "2024-12-25",
  "departure_time": "12:00",
  "passenger_name": "Ali Mohammadi",
  "national_id": "1234567890",
  "phone": "09121234567",
  "price": 250000,
  "status": "confirmed",
  "booking_date": "2024-12-20 14:30:00"
}
```

### Cancellation Response
```json
{
  "success": true,
  "ticket_id": "TCK-10001",
  "original_price": 250000,
  "refund_amount": 200000,
  "refund_percentage": 80,
  "cancellation_policy": "80% refund (55.2 hours before departure)"
}
```

## 🎓 Learning Objectives

This project demonstrates:

1. **Advanced Prompt Engineering**
   - System prompt design with role definition
   - Tool-aware prompting
   - Few-shot learning examples
   - Dynamic context injection

2. **LLM Orchestration**
   - Function calling with Groq
   - Multi-turn conversations
   - Tool result integration
   - Error handling and recovery

3. **Natural Language Processing**
   - Bilingual conversation handling
   - Automatic language detection
   - Date/time parsing
   - Intent recognition without rules

4. **RAG Implementation**
   - Vector database with ChromaDB
   - Multilingual embeddings
   - Semantic search
   - Context retrieval

5. **API Integration**
   - Web search (Tavily)
   - Simulated business logic
   - RESTful patterns
   - Error handling

## 🔧 Customization

### Add Company Knowledge

Create text files in the `data/` directory:

```bash
# Example: data/policies.txt
echo "Your company policies here" > data/policies.txt
```

The system will automatically load and index these files.

### Modify Prompts

Edit `prompts.py` to customize:
- System instructions
- Conversation examples
- Tool descriptions
- Language handling

### Add New Cities

Edit `src/tools.py` in the `TicketManagementAPI` class:

```python
self.valid_cities = [
    "Tehran", "Isfahan", "Shiraz", "Mashhad", 
    "YourNewCity"  # Add here
]
```

### Adjust Pricing

Modify the `base_prices` dictionary in `src/tools.py`:

```python
self.base_prices = {
    ("Tehran", "Isfahan"): 250000,
    ("Tehran", "YourCity"): 300000  # Add routes
}
```

## 🐛 Troubleshooting

### Error: "GROQ_API_KEY is required"
- Make sure you've created a `.env` file
- Add your Groq API key to the file
- Restart the application

### Warning: "Using mock search results"
- This is normal if TAVILY_API_KEY is not set
- The system will use predefined mock responses
- Add Tavily API key for real web search

### ChromaDB Issues
```bash
# Clear and rebuild vector database
rm -rf chroma_db/
python run.py
```

### Conversation Not Working
- Check API key validity
- Verify internet connection
- Check console logs for errors

## 📝 Best Practices

### For Production Use

1. **Database**: Replace in-memory storage with persistent database (PostgreSQL, MongoDB)
2. **Authentication**: Add user authentication and session management
3. **Logging**: Implement comprehensive logging (e.g., with structlog)
4. **Monitoring**: Add performance monitoring and error tracking
5. **Caching**: Cache frequent queries to reduce API calls
6. **Rate Limiting**: Implement rate limiting for API endpoints
7. **Testing**: Add unit tests and integration tests

### Security Considerations

- Never commit `.env` file with real API keys
- Use environment-specific configurations
- Validate all user inputs
- Sanitize database queries
- Implement proper error handling
- Use HTTPS in production

## 🤝 Contributing

This is an educational project. Feel free to:
- Extend functionality
- Improve prompts
- Add new tools
- Enhance UI/UX
- Write documentation

## 📄 License

This project is for educational purposes as part of a prompt engineering course.

## 🙏 Acknowledgments

- **Groq**: Fast LLM inference
- **Chainlit**: Modern chatbot framework
- **ChromaDB**: Vector database
- **Tavily**: Web search API

## 📧 Support

For questions or issues:
1. Check the troubleshooting section
2. Review console logs
3. Verify API keys and configuration
4. Check Groq and Tavily service status

---

**Built with ❤️ for learning advanced AI prompt engineering**