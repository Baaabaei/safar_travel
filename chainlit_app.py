"""
Safar Travel - Chainlit Application
Main entry point for the customer service chatbot
"""

import chainlit as cl
from src.manager import SafarAgent
from typing import Optional


# Global agent instance (one per user session)
agent: Optional[SafarAgent] = None


@cl.on_chat_start
async def start():
    """Initialize chat session"""
    global agent
    
    try:
        # Create new agent for this session
        agent = SafarAgent()
        
        # Welcome message
        welcome_message = """
Hello! Welcome to Safar Travel 🌍

I'm your AI customer service assistant. I can help you with:

✈️ **Ticket Booking** - Reserve tickets for domestic Iranian destinations
🚫 **Ticket Cancellation** - Cancel existing reservations with refund information  
ℹ️ **Ticket Information** - Check your booking details
🗺️ **Travel Recommendations** - Get personalized destination suggestions

How can I assist you today?
چطور می‌تونم کمکتون کنم؟
        """
        
        await cl.Message(content=welcome_message).send()
        
        # Store agent in user session
        cl.user_session.set("agent", agent)
        
    except Exception as e:
        error_msg = f"❌ Failed to initialize: {str(e)}\n\nPlease make sure GROQ_API_KEY is set in your environment."
        await cl.Message(content=error_msg).send()


@cl.on_message
async def main(message: cl.Message):
    """Handle incoming messages"""
    
    try:
        # Get agent from session
        agent = cl.user_session.get("agent")
        
        if not agent:
            await cl.Message(content="❌ Session error. Please refresh the page.").send()
            return
        
        # Show typing indicator
        async with cl.Step(name="Processing") as step:
            # Process message with agent
            response = agent.process_message(message.content)
            
            step.output = "✓ Complete"
        
        # Send response
        await cl.Message(content=response).send()
        
    except Exception as e:
        error_msg = f"❌ An error occurred: {str(e)}\n\nPlease try again or contact support."
        await cl.Message(content=error_msg).send()


@cl.on_chat_end
async def end():
    """Clean up when chat ends"""
    print("👋 Chat session ended")


# ============================================================================
# CHAINLIT SETTINGS
# ============================================================================

@cl.set_starters
async def set_starters():
    """Define starter prompts for users"""
    return [
        cl.Starter(
            label="Book a Ticket 🎫",
            message="I want to book a ticket to Isfahan for tomorrow",
            icon="/public/ticket.svg",
        ),
        cl.Starter(
            label="Travel Recommendations 🗺️",
            message="What are the best places to visit in Iran during spring?",
            icon="/public/travel.svg",
        ),
        cl.Starter(
            label="Cancel Ticket ❌",
            message="I need to cancel my ticket TCK-10001",
            icon="/public/cancel.svg",
        ),
        cl.Starter(
            label="Ticket Info ℹ️",
            message="Can you show me the details of my ticket?",
            icon="/public/info.svg",
        ),
    ]


@cl.author_rename
def rename(orig_author: str):
    """Rename message authors for better UX"""
    mapping = {
        "Chatbot": "Safar Travel",
        "User": "You"
    }
    return mapping.get(orig_author, orig_author)


# ============================================================================
# ADDITIONAL FEATURES
# ============================================================================

@cl.on_settings_update
async def setup_settings(settings):
    """Handle settings updates"""
    print(f"Settings updated: {settings}")


@cl.action_callback("reset_conversation")
async def on_action(action: cl.Action):
    """Handle action button clicks"""
    agent = cl.user_session.get("agent")
    if agent:
        agent.reset_conversation()
        await cl.Message(content="🔄 Conversation reset. How can I help you?").send()
    
    # Remove the action button after clicking
    await action.remove()


# Add action button to messages (optional)
@cl.on_message
async def add_actions(message: cl.Message):
    """Add action buttons to messages if needed"""
    # Example: Add reset button after every 10 messages
    agent = cl.user_session.get("agent")
    if agent and len(agent.conversation_history) % 10 == 0:
        actions = [
            cl.Action(
                name="reset_conversation",
                value="reset",
                label="🔄 Start New Conversation",
                description="Clear conversation history and start fresh"
            )
        ]
        await cl.Message(
            content="",
            actions=actions
        ).send()