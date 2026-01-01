"""
Safar Travel - Agent Manager
LLM orchestration with function calling and conversation management
"""

import os
import json
from typing import List, Dict, Any, Optional
from groq import Groq
from prompts import get_system_prompt, get_tool_descriptions
from src.tools import ToolManager


class SafarAgent:
    """Main conversational agent for Safar Travel customer service"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is required")
        
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"  # Updated model
        self.tool_manager = ToolManager()
        
        # Conversation history (stored in memory)
        self.conversation_history: List[Dict[str, Any]] = []
        
        # System prompt
        self.system_prompt = get_system_prompt()
        self.tools = get_tool_descriptions()
        
        print(f"✅ Safar Agent initialized with model: {self.model}")
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def add_tool_call(self, tool_calls: List[Dict], tool_responses: List[Dict]):
        """Add tool calls and responses to conversation history"""
        # Add assistant message with tool calls
        self.conversation_history.append({
            "role": "assistant",
            "content": "",
            "tool_calls": tool_calls
        })
        
        # Add tool responses
        for response in tool_responses:
            self.conversation_history.append({
                "role": "tool",
                "content": json.dumps(response["result"]),
                "tool_call_id": response["tool_call_id"]
            })
    
    def _prepare_messages(self, user_message: str) -> List[Dict[str, Any]]:
        """Prepare messages for API call including system prompt and history"""
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        messages.extend(self.conversation_history)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    def _execute_tools(self, tool_calls: List[Any]) -> List[Dict[str, Any]]:
        """
        Execute tool calls and return results
        
        Args:
            tool_calls: List of tool calls from the LLM
            
        Returns:
            List of tool results
        """
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            
            try:
                # Parse parameters
                parameters = json.loads(tool_call.function.arguments)
                
                print(f"🔧 Executing tool: {tool_name}")
                print(f"   Parameters: {parameters}")
                
                # Execute tool
                result = self.tool_manager.execute_tool(tool_name, parameters)
                
                print(f"   ✓ Result: {result.get('success', False)}")
                
                results.append({
                    "tool_call_id": tool_call.id,
                    "result": result
                })
                
            except Exception as e:
                print(f"❌ Tool execution error: {e}")
                results.append({
                    "tool_call_id": tool_call.id,
                    "result": {
                        "success": False,
                        "error": f"Tool execution failed: {str(e)}"
                    }
                })
        
        return results
    
    def process_message(self, user_message: str, max_iterations: int = 5) -> str:
        """
        Process a user message with potential tool calls
        
        Args:
            user_message: The user's message
            max_iterations: Maximum number of tool calling iterations
            
        Returns:
            The agent's response
        """
        try:
            print(f"\n💬 User: {user_message[:100]}...")
            
            # Add user message to history
            self.add_message("user", user_message)
            
            # Prepare messages
            messages = self._prepare_messages(user_message)
            
            # Iterative tool calling loop
            iteration = 0
            while iteration < max_iterations:
                iteration += 1
                print(f"\n🔄 Iteration {iteration}")
                
                # Call LLM
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tools,
                    tool_choice="auto",
                    temperature=0.7,
                    max_tokens=2000
                )
                
                assistant_message = response.choices[0].message
                
                # Check if there are tool calls
                if assistant_message.tool_calls:
                    print(f"🛠️  LLM requested {len(assistant_message.tool_calls)} tool call(s)")
                    
                    # Execute tools
                    tool_results = self._execute_tools(assistant_message.tool_calls)
                    
                    # Convert tool calls to dict format for history
                    tool_calls_dict = [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                    
                    # Add tool calls and results to history
                    self.add_tool_call(tool_calls_dict, tool_results)
                    
                    # Prepare messages for next iteration
                    messages = [{"role": "system", "content": self.system_prompt}]
                    messages.extend(self.conversation_history)
                    
                    # Continue loop to get final response
                    continue
                
                else:
                    # No more tool calls, return final response
                    final_response = assistant_message.content
                    
                    # Add assistant response to history
                    self.add_message("assistant", final_response)
                    
                    print(f"\n✅ Assistant: {final_response[:150]}...")
                    return final_response
            
            # Max iterations reached
            return "I apologize, but I'm having trouble processing your request. Could you please try rephrasing or breaking it down?"
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            error_response = "I apologize, but I encountered an error. Please try again or contact support if the issue persists."
            self.add_message("assistant", error_response)
            return error_response
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
        print("🔄 Conversation reset")
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the conversation"""
        return f"Messages: {len(self.conversation_history)}"


class ConversationManager:
    """Manage multiple conversation sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, SafarAgent] = {}
    
    def get_or_create_session(self, session_id: str) -> SafarAgent:
        """Get existing session or create new one"""
        if session_id not in self.sessions:
            self.sessions[session_id] = SafarAgent()
            print(f"📝 Created new session: {session_id}")
        return self.sessions[session_id]
    
    def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            print(f"🗑️  Deleted session: {session_id}")
    
    def list_sessions(self) -> List[str]:
        """List all active sessions"""
        return list(self.sessions.keys())


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def format_tool_result(result: Dict[str, Any], tool_name: str) -> str:
    """Format tool results for display to user (optional, for debugging)"""
    
    if not result.get("success"):
        return f"❌ {tool_name} failed: {result.get('error', 'Unknown error')}"
    
    if tool_name == "web_search":
        answer = result.get("answer", "")
        count = result.get("count", 0)
        return f"🌐 Web Search: Found {count} results\n{answer[:200]}..."
    
    elif tool_name == "search_knowledge_base":
        count = result.get("count", 0)
        if count > 0:
            top_result = result["results"][0]["content"][:200]
            return f"📚 Knowledge Base: {count} documents found\n{top_result}..."
        return "📚 Knowledge Base: No relevant information found"
    
    elif tool_name == "book_ticket":
        ticket = result.get("ticket", {})
        return f"✅ Ticket Booked: {ticket.get('ticket_id')} - {ticket.get('origin')} → {ticket.get('destination')}"
    
    elif tool_name == "cancel_ticket":
        return f"✅ Ticket Cancelled: Refund {result.get('refund_amount', 0)} IRR"
    
    elif tool_name == "get_ticket_info":
        ticket = result.get("ticket", {})
        return f"🎫 Ticket Info: {ticket.get('ticket_id')} - Status: {ticket.get('status')}"
    
    return f"✓ {tool_name} completed successfully"