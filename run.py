#!/usr/bin/env python3
"""
Safar Travel - Startup Script
Run this file to start the Chainlit application
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv


def check_environment():
    """Check if required environment variables are set"""
    load_dotenv()
    
    required_vars = ["GROQ_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Error: Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease:")
        print("1. Copy .env.example to .env")
        print("2. Fill in your API keys")
        print("3. Run this script again")
        sys.exit(1)
    
    print("✅ Environment variables loaded successfully")
    
    # Check optional variables
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️  Warning: TAVILY_API_KEY not set. Using mock search results.")


def create_data_directory():
    """Create data directory for knowledge base if it doesn't exist"""
    data_dir = Path("./data")
    if not data_dir.exists():
        data_dir.mkdir(parents=True)
        print(f"📁 Created data directory: {data_dir}")
        
        # Create sample knowledge base file
        sample_file = data_dir / "sample_info.txt"
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write("""Safar Travel Company Information

About Us:
Safar Travel is Iran's leading online ticket booking platform, providing seamless travel experiences 
for domestic destinations. We pride ourselves on excellent customer service and competitive pricing.

Contact Information:
- Email: support@safartravel.ir  
- Phone: +98 21 1234 5678
- Office Hours: 8:00 AM - 8:00 PM (Tehran Time)

Special Offers:
- Early bird discount: Book 7+ days in advance for 10% off
- Group bookings: 5+ passengers get 15% discount
- Student discount: 20% off with valid student ID
""")
        print(f"📝 Created sample knowledge base file")


def main():
    """Main startup function"""
    print("=" * 60)
    print("🚀 Starting Safar Travel Customer Service Chatbot")
    print("=" * 60)
    print()
    
    # Check environment
    check_environment()
    
    # Create data directory
    create_data_directory()
    
    print()
    print("=" * 60)
    print("✨ Launching Chainlit Application...")
    print("=" * 60)
    print()
    print("📱 Open your browser and navigate to: http://localhost:8000")
    print("🛑 Press Ctrl+C to stop the server")
    print()
    
    # Run chainlit
    os.system("chainlit run chainlit_app.py -w")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down Safar Travel chatbot...")
        print("Thank you for using our service!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)