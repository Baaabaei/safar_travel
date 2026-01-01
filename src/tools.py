import os
import random
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import chromadb
from chromadb.utils import embedding_functions
 
class WebSearchTool:
    """Real-time web search for travel information using Tavily API"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            print("⚠️  Warning: TAVILY_API_KEY not set. Web search will return mock data.")
    
    def search(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Search the web for travel-related information
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with search results
        """
        try:
            if not self.api_key:
                return self._mock_search(query)
            
            # Real Tavily API integration
            from tavily import TavilyClient
            client = TavilyClient(api_key=self.api_key)
            
            response = client.search(
                query=query,
                max_results=max_results,
                search_depth="basic",
                include_answer=True
            )
            
            return {
                "success": True,
                "query": query,
                "answer": response.get("answer", ""),
                "results": response.get("results", []),
                "count": len(response.get("results", []))
            }
            
        except Exception as e:
            print(f"❌ Web search error: {e}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    def _mock_search(self, query: str) -> Dict[str, Any]:
        """Mock search results for testing without API key"""
        query_lower = query.lower()
        
        # Mock responses for common queries
        if "shiraz" in query_lower or "شیراز" in query_lower:
            return {
                "success": True,
                "query": query,
                "answer": "Shiraz is known as the city of poets, literature, wine, and flowers. Famous attractions include Persepolis, Nasir-ol-Molk Mosque (Pink Mosque), Eram Garden, and the tombs of Hafez and Saadi.",
                "results": [
                    {
                        "title": "Top Things to Do in Shiraz",
                        "url": "https://example.com/shiraz-guide",
                        "content": "Shiraz offers stunning historical sites including Persepolis, beautiful gardens like Eram and Afif-Abad, and the poetic atmosphere of Hafez tomb. Best visited in spring (March-May).",
                        "score": 0.95
                    }
                ],
                "count": 1
            }
        
        elif "isfahan" in query_lower or "اصفهان" in query_lower:
            return {
                "success": True,
                "query": query,
                "answer": "Isfahan is famous for its Persian-Islamic architecture, Naqsh-e Jahan Square, historic bridges over Zayandeh River, and the phrase 'Isfahan is half the world' referring to its beauty.",
                "results": [
                    {
                        "title": "Isfahan Travel Guide",
                        "url": "https://example.com/isfahan",
                        "content": "Isfahan features stunning architecture including Si-o-se-pol Bridge, Sheikh Lotfollah Mosque, and Ali Qapu Palace. The city is particularly beautiful during sunset.",
                        "score": 0.92
                    }
                ],
                "count": 1
            }
        
        elif "weather" in query_lower or "آب و هوا" in query_lower:
            return {
                "success": True,
                "query": query,
                "answer": "Current weather conditions vary by region. Spring (March-May) and autumn (September-November) are generally the best times to visit Iran with mild temperatures.",
                "results": [
                    {
                        "title": "Iran Weather Information",
                        "url": "https://example.com/weather",
                        "content": "Iran has diverse climate zones. Northern regions have moderate weather, central areas are dry, and southern regions are hot and humid. Check specific city forecasts for accurate information.",
                        "score": 0.88
                    }
                ],
                "count": 1
            }
        
        else:
            return {
                "success": True,
                "query": query,
                "answer": f"Information about '{query}' in Iran varies by season and region. Iran offers diverse travel experiences from historical sites to natural landscapes.",
                "results": [
                    {
                        "title": f"Travel Information: {query}",
                        "url": "https://example.com/travel-info",
                        "content": f"For detailed information about {query}, consider factors like season, weather, local events, and travel requirements. Iran's tourism infrastructure continues to develop with various options for travelers.",
                        "score": 0.75
                    }
                ],
                "count": 1
            }

 
class RAGSystem:
    """Retrieval-Augmented Generation system for company knowledge"""
    
    def __init__(self, data_path: str = "./data", collection_name: str = "safar_knowledge"):
        self.data_path = data_path
        self.collection_name = collection_name
        self.client = chromadb.Client()
        
        # Use multilingual embedding for Persian support
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        self.collection = None
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Initialize or load the ChromaDB collection"""
        try:
            # Try to get existing collection
            self.collection = self.client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
            print(f"✅ Loaded existing knowledge base: {self.collection_name}")
        except:
            # Create new collection
            self.collection = self.client.create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
            self._load_knowledge_base()
            print(f"✅ Created new knowledge base: {self.collection_name}")
    
    def _load_knowledge_base(self):
        """Load company knowledge from data directory"""
        
        # Default knowledge base content
        knowledge_docs = [
            {
                "id": "policy_cancellation",
                "text": """Safar Travel Cancellation Policy:
                
                - Cancellations made 48+ hours before departure: 80% refund
                - Cancellations made 24-48 hours before departure: 50% refund  
                - Cancellations made less than 24 hours before departure: 20% refund
                - No-show (failure to board): No refund
                
                Refunds are processed within 7-10 business days to the original payment method.
                Cancellation requests must include the ticket ID.""",
                "metadata": {"category": "policy", "language": "en", "topic": "cancellation"}
            },
            {
                "id": "policy_cancellation_fa",
                "text": """سیاست لغو بلیط سفر تراول:
                
                - لغو بیش از ۴۸ ساعت قبل از پرواز: بازگشت ۸۰٪ وجه
                - لغو بین ۲۴ تا ۴۸ ساعت قبل از پرواز: بازگشت ۵۰٪ وجه
                - لغو کمتر از ۲۴ ساعت قبل از پرواز: بازگشت ۲۰٪ وجه
                - عدم حضور در پرواز: بدون بازگشت وجه
                
                بازگشت وجه ظرف ۷ تا ۱۰ روز کاری انجام می‌شود.""",
                "metadata": {"category": "policy", "language": "fa", "topic": "cancellation"}
            },
            {
                "id": "policy_booking",
                "text": """Safar Travel Booking Policy:
                
                - Advance booking required: Minimum 2 hours before departure
                - Valid national ID required for all passengers
                - Children under 2 years travel free (no seat)
                - Children 2-12 years receive 25% discount
                - Name changes not allowed after booking
                - Baggage allowance: 20kg checked, 5kg carry-on
                
                Payment methods: Credit cards, debit cards, online banking""",
                "metadata": {"category": "policy", "language": "en", "topic": "booking"}
            },
            {
                "id": "policy_booking_fa",
                "text": """سیاست رزرو بلیط سفر تراول:
                
                - رزرو حداقل ۲ ساعت قبل از پرواز الزامی است
                - کد ملی معتبر برای تمام مسافران ضروری است  
                - کودکان زیر ۲ سال رایگان (بدون صندلی)
                - کودکان ۲ تا ۱۲ سال: ۲۵٪ تخفیف
                - تغییر نام پس از رزرو امکان‌پذیر نیست
                - بار مجاز: ۲۰ کیلو بار چک شده، ۵ کیلو بار همراه
                
                روش‌های پرداخت: کارت اعتباری، کارت بانکی، پرداخت اینترنتی""",
                "metadata": {"category": "policy", "language": "fa", "topic": "booking"}
            },
            {
                "id": "faq_modification",
                "text": """Frequently Asked Questions - Ticket Modifications:
                
                Q: Can I change my travel date?
                A: Yes, date changes are allowed up to 24 hours before departure with a 50,000 IRR modification fee.
                
                Q: Can I change the passenger name?
                A: No, passenger names cannot be changed after booking. You must cancel and rebook.
                
                Q: Can I upgrade my seat?
                A: Yes, seat upgrades are available subject to availability. Contact customer service.
                
                Q: What if I miss my flight?
                A: Missed flights are considered no-shows with no refund. You must purchase a new ticket.""",
                "metadata": {"category": "faq", "language": "en", "topic": "modification"}
            },
            {
                "id": "faq_payment",
                "text": """Payment and Pricing Information:
                
                - All prices shown in Iranian Rial (IRR)
                - Prices include taxes and fees
                - Secure payment gateway with encryption
                - Accepted cards: Visa, Mastercard, Shetab
                - E-tickets sent via SMS and email
                - Receipt available in customer account
                
                For payment issues, contact: support@safartravel.ir""",
                "metadata": {"category": "faq", "language": "en", "topic": "payment"}
            },
            {
                "id": "service_destinations",
                "text": """Safar Travel Domestic Destinations:
                
                Major cities served:
                - Tehran (تهران) - Capital city, business hub
                - Isfahan (اصفهان) - Historical architecture  
                - Shiraz (شیراز) - City of poets and gardens
                - Mashhad (مشهد) - Religious pilgrimage site
                - Tabriz (تبریز) - Cultural heritage
                - Yazd (یزد) - Desert city, Zoroastrian sites
                - Kerman (کرمان) - Gateway to desert attractions
                - Ahvaz (اهواز) - Southern Iran
                - Kish Island (کیش) - Beach resort
                
                Daily flights to all major destinations.""",
                "metadata": {"category": "service", "language": "en", "topic": "destinations"}
            }
        ]
        
        # Load from files if they exist
        if os.path.exists(self.data_path):
            for filename in os.listdir(self.data_path):
                if filename.endswith(".txt"):
                    filepath = os.path.join(self.data_path, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        knowledge_docs.append({
                            "id": f"file_{filename}",
                            "text": content,
                            "metadata": {"category": "file", "source": filename}
                        })
        
        # Add documents to collection
        if knowledge_docs:
            self.collection.add(
                documents=[doc["text"] for doc in knowledge_docs],
                metadatas=[doc["metadata"] for doc in knowledge_docs],
                ids=[doc["id"] for doc in knowledge_docs]
            )
            print(f"📚 Loaded {len(knowledge_docs)} documents into knowledge base")
    
    def search(self, query: str, n_results: int = 3) -> Dict[str, Any]:
        """
        Search the knowledge base for relevant information
        
        Args:
            query: Search query string
            n_results: Number of results to return
            
        Returns:
            Dictionary with search results
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            documents = results['documents'][0] if results['documents'] else []
            metadatas = results['metadatas'][0] if results['metadatas'] else []
            distances = results['distances'][0] if results['distances'] else []
            
            return {
                "success": True,
                "query": query,
                "results": [
                    {
                        "content": doc,
                        "metadata": meta,
                        "relevance_score": 1 - dist  # Convert distance to similarity
                    }
                    for doc, meta, dist in zip(documents, metadatas, distances)
                ],
                "count": len(documents)
            }
            
        except Exception as e:
            print(f"❌ RAG search error: {e}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }


 
class TicketManagementAPI:
    """Simulated ticket booking, cancellation, and information retrieval API"""
    
    def __init__(self):
        self.tickets = {}  # In-memory ticket storage
        self.ticket_counter = 10000
        
        # Iranian cities for validation
        self.valid_cities = [
            "Tehran", "Isfahan", "Shiraz", "Mashhad", "Tabriz",
            "Yazd", "Kerman", "Ahvaz", "Kish", "Qom",
            "Karaj", "Urmia", "Rasht", "Kermanshah", "Zahedan"
        ]
        
        # Pricing matrix (base prices in IRR)
        self.base_prices = {
            ("Tehran", "Isfahan"): 250000,
            ("Tehran", "Shiraz"): 300000,
            ("Tehran", "Mashhad"): 350000,
            ("Tehran", "Tabriz"): 280000,
            ("Tehran", "Kish"): 400000,
        }
    
    def _generate_ticket_id(self) -> str:
        """Generate unique ticket ID"""
        self.ticket_counter += 1
        return f"TCK-{self.ticket_counter}"
    
    def _calculate_price(self, origin: str, destination: str) -> int:
        """Calculate ticket price based on route"""
        route = (origin, destination)
        reverse_route = (destination, origin)
        
        if route in self.base_prices:
            return self.base_prices[route]
        elif reverse_route in self.base_prices:
            return self.base_prices[reverse_route]
        else:
            # Default pricing for unknown routes
            return random.randint(200000, 500000)
    
    def _calculate_refund(self, price: int, hours_until_departure: float) -> int:
        """Calculate refund amount based on cancellation time"""
        if hours_until_departure >= 48:
            return int(price * 0.8)  # 80% refund
        elif hours_until_departure >= 24:
            return int(price * 0.5)  # 50% refund
        elif hours_until_departure > 0:
            return int(price * 0.2)  # 20% refund
        else:
            return 0  # No refund for past dates
    
    def _validate_date(self, date_str: str) -> tuple[bool, str]:
        """Validate date format and ensure it's in the future"""
        try:
            travel_date = datetime.strptime(date_str, "%Y-%m-%d")
            today = datetime.now()
            
            if travel_date.date() < today.date():
                return False, "Travel date must be in the future"
            
            min_booking_time = today + timedelta(hours=2)
            if travel_date < min_booking_time:
                return False, "Bookings must be made at least 2 hours in advance"
            
            return True, ""
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"
    
    def book_ticket(self, origin: str, destination: str, travel_date: str,
                   passenger_name: str, national_id: str, phone: str) -> Dict[str, Any]:
        """
        Book a new ticket
        
        Args:
            origin: Departure city
            destination: Arrival city
            travel_date: Travel date in YYYY-MM-DD format
            passenger_name: Full name of passenger
            national_id: National ID number
            phone: Contact phone number
            
        Returns:
            Dictionary with booking confirmation or error
        """
        try:
            # Validate inputs
            if origin not in self.valid_cities:
                return {
                    "success": False,
                    "error": f"Invalid origin city: {origin}. Must be one of: {', '.join(self.valid_cities)}"
                }
            
            if destination not in self.valid_cities:
                return {
                    "success": False,
                    "error": f"Invalid destination city: {destination}"
                }
            
            if origin == destination:
                return {
                    "success": False,
                    "error": "Origin and destination cannot be the same"
                }
            
            # Validate date
            is_valid, error_msg = self._validate_date(travel_date)
            if not is_valid:
                return {"success": False, "error": error_msg}
            
            # Validate national ID (should be 10 digits)
            if not national_id.isdigit() or len(national_id) != 10:
                return {
                    "success": False,
                    "error": "National ID must be exactly 10 digits"
                }
            
            # Generate ticket
            ticket_id = self._generate_ticket_id()
            price = self._calculate_price(origin, destination)
            departure_time = random.choice(["08:00", "12:00", "16:00", "20:00"])
            
            ticket_data = {
                "ticket_id": ticket_id,
                "origin": origin,
                "destination": destination,
                "travel_date": travel_date,
                "departure_time": departure_time,
                "passenger_name": passenger_name,
                "national_id": national_id,
                "phone": phone,
                "price": price,
                "status": "confirmed",
                "booking_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            self.tickets[ticket_id] = ticket_data
            
            return {
                "success": True,
                "message": "Ticket booked successfully",
                "ticket": ticket_data
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Booking failed: {str(e)}"
            }
    
    def cancel_ticket(self, ticket_id: str) -> Dict[str, Any]:
        """
        Cancel an existing ticket
        
        Args:
            ticket_id: ID of ticket to cancel
            
        Returns:
            Dictionary with cancellation confirmation
        """
        try:
            if ticket_id not in self.tickets:
                return {
                    "success": False,
                    "error": f"Ticket not found: {ticket_id}"
                }
            
            ticket = self.tickets[ticket_id]
            
            if ticket["status"] == "cancelled":
                return {
                    "success": False,
                    "error": "This ticket has already been cancelled"
                }
            
            # Calculate refund
            travel_datetime = datetime.strptime(
                f"{ticket['travel_date']} {ticket['departure_time']}",
                "%Y-%m-%d %H:%M"
            )
            hours_until = (travel_datetime - datetime.now()).total_seconds() / 3600
            refund_amount = self._calculate_refund(ticket["price"], hours_until)
            refund_percentage = int((refund_amount / ticket["price"]) * 100)
            
            # Update ticket status
            ticket["status"] = "cancelled"
            ticket["cancellation_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ticket["refund_amount"] = refund_amount
            
            return {
                "success": True,
                "message": "Ticket cancelled successfully",
                "ticket_id": ticket_id,
                "original_price": ticket["price"],
                "refund_amount": refund_amount,
                "refund_percentage": refund_percentage,
                "cancellation_policy": f"{refund_percentage}% refund ({hours_until:.1f} hours before departure)"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Cancellation failed: {str(e)}"
            }
    
    def get_ticket_info(self, ticket_id: str) -> Dict[str, Any]:
        """
        Retrieve ticket information
        
        Args:
            ticket_id: ID of ticket to retrieve
            
        Returns:
            Dictionary with ticket information
        """
        try:
            if ticket_id not in self.tickets:
                return {
                    "success": False,
                    "error": f"Ticket not found: {ticket_id}"
                }
            
            ticket = self.tickets[ticket_id]
            
            return {
                "success": True,
                "ticket": ticket
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to retrieve ticket: {str(e)}"
            }

 
class ToolManager:
    """Unified manager for all tools"""
    
    def __init__(self):
        self.web_search = WebSearchTool()
        self.rag_system = RAGSystem()
        self.ticket_api = TicketManagementAPI()
    
    def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool by name with given parameters
        
        Args:
            tool_name: Name of the tool to execute
            parameters: Dictionary of parameters for the tool
            
        Returns:
            Tool execution results
        """
        if tool_name == "web_search":
            return self.web_search.search(parameters.get("query", ""))
        
        elif tool_name == "search_knowledge_base":
            return self.rag_system.search(parameters.get("query", ""))
        
        elif tool_name == "book_ticket":
            return self.ticket_api.book_ticket(
                origin=parameters.get("origin"),
                destination=parameters.get("destination"),
                travel_date=parameters.get("travel_date"),
                passenger_name=parameters.get("passenger_name"),
                national_id=parameters.get("national_id"),
                phone=parameters.get("phone")
            )
        
        elif tool_name == "cancel_ticket":
            return self.ticket_api.cancel_ticket(parameters.get("ticket_id"))
        
        elif tool_name == "get_ticket_info":
            return self.ticket_api.get_ticket_info(parameters.get("ticket_id"))
        
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }