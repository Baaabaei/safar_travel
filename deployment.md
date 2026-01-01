# Safar Travel - Deployment Guide

Complete guide for setting up and deploying the Safar Travel chatbot.

## 📋 Pre-Deployment Checklist

### System Requirements

- **Python**: 3.9 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 2GB free space
- **OS**: Linux, macOS, or Windows
- **Internet**: Required for API calls

### Required API Keys

1. **Groq API** (Required)
   - Sign up: https://console.groq.com/
   - Create API key
   - Free tier available

2. **Tavily Search API** (Optional but recommended)
   - Sign up: https://tavily.com/
   - Get API key
   - Free tier: 1000 searches/month

## 🚀 Installation Methods

### Method 1: Standard Installation (Recommended)

```bash
# 1. Clone/download project
cd safar-travel

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Setup environment variables
cp .env.example .env
# Edit .env with your API keys

# 6. Run the application
python run.py
```

### Method 2: Poetry Installation

```bash
# 1. Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 2. Initialize project
poetry init

# 3. Add dependencies
poetry add chainlit groq chromadb sentence-transformers tavily-python python-dotenv

# 4. Setup environment
cp .env.example .env
# Edit .env

# 5. Run
poetry run python run.py
```

### Method 3: Docker Installation

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create data directory
RUN mkdir -p data

# Expose port
EXPOSE 8000

# Run application
CMD ["chainlit", "run", "chainlit_app.py", "--host", "0.0.0.0", "--port", "8000"]
```

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  safar-travel:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      - TAVILY_API_KEY=${TAVILY_API_KEY}
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

Run with Docker:

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## 🔧 Configuration

### Environment Variables

Edit `.env`:

```bash
# Required
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxx

# Optional
TAVILY_API_KEY=tvly-xxxxxxxxxxxxxxxxxxxxxx

# Chainlit Configuration (optional)
CHAINLIT_URL=http://localhost:8000
CHAINLIT_AUTH_SECRET=your-secret-key-here

# LLM Configuration (optional)
LLM_MODEL=llama-3.3-70b-versatile
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000
```

### Advanced Configuration

Create `config.py`:

```python
"""Application configuration"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    
    # LLM Settings
    LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))
    
    # Application Settings
    DATA_PATH = "./data"
    COLLECTION_NAME = "safar_knowledge"
    MAX_CONVERSATION_HISTORY = 50
    
    # Feature Flags
    ENABLE_WEB_SEARCH = os.getenv("ENABLE_WEB_SEARCH", "true").lower() == "true"
    ENABLE_ANALYTICS = os.getenv("ENABLE_ANALYTICS", "false").lower() == "true"
```

## 🌐 Production Deployment

### Option 1: Deploy to Cloud (Railway)

1. **Create Railway Account**: https://railway.app/

2. **Install Railway CLI**:
```bash
npm install -g @railway/cli
railway login
```

3. **Initialize Project**:
```bash
railway init
```

4. **Add Environment Variables**:
```bash
railway variables set GROQ_API_KEY=your_key_here
railway variables set TAVILY_API_KEY=your_key_here
```

5. **Deploy**:
```bash
railway up
```

### Option 2: Deploy to Heroku

1. **Create `Procfile`**:
```
web: chainlit run chainlit_app.py --host 0.0.0.0 --port $PORT
```

2. **Create `runtime.txt`**:
```
python-3.11.5
```

3. **Deploy**:
```bash
# Login to Heroku
heroku login

# Create app
heroku create safar-travel-chatbot

# Set environment variables
heroku config:set GROQ_API_KEY=your_key_here
heroku config:set TAVILY_API_KEY=your_key_here

# Deploy
git push heroku main

# Open app
heroku open
```

### Option 3: Deploy to AWS EC2

1. **Launch EC2 Instance**:
   - Ubuntu 22.04 LTS
   - t2.medium or larger
   - Open port 8000

2. **Connect and Setup**:
```bash
# SSH to instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3-pip python3-venv -y

# Clone project
git clone your-repo-url
cd safar-travel

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
nano .env
# Add your API keys

# Run with systemd (see below)
```

3. **Create Systemd Service** (`/etc/systemd/system/safar-travel.service`):
```ini
[Unit]
Description=Safar Travel Chatbot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/safar-travel
Environment="PATH=/home/ubuntu/safar-travel/venv/bin"
ExecStart=/home/ubuntu/safar-travel/venv/bin/chainlit run chainlit_app.py --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

4. **Start Service**:
```bash
sudo systemctl daemon-reload
sudo systemctl enable safar-travel
sudo systemctl start safar-travel
sudo systemctl status safar-travel
```

5. **Setup Nginx Reverse Proxy**:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Option 4: Deploy to DigitalOcean

1. **Create Droplet**: Ubuntu 22.04, Basic plan

2. **Setup Application**:
```bash
# Follow AWS EC2 setup steps above
```

3. **Use App Platform** (Alternative):
   - Create new app from GitHub repo
   - Set environment variables in dashboard
   - Deploy automatically

## 🔒 Security Hardening

### 1. API Key Management

```python
# Use secrets management
from cryptography.fernet import Fernet

class SecureConfig:
    _cipher = Fernet(os.getenv("ENCRYPTION_KEY").encode())
    
    @classmethod
    def get_api_key(cls, key_name):
        encrypted = os.getenv(f"{key_name}_ENCRYPTED")
        return cls._cipher.decrypt(encrypted.encode()).decode()
```

### 2. Rate Limiting

```python
# Add to chainlit_app.py
from collections import defaultdict
from datetime import datetime, timedelta

class RateLimiter:
    def __init__(self, max_requests=10, window_seconds=60):
        self.max_requests = max_requests
        self.window = timedelta(seconds=window_seconds)
        self.requests = defaultdict(list)
    
    def is_allowed(self, user_id):
        now = datetime.now()
        user_requests = self.requests[user_id]
        
        # Remove old requests
        user_requests[:] = [
            req_time for req_time in user_requests
            if now - req_time < self.window
        ]
        
        if len(user_requests) >= self.max_requests:
            return False
        
        user_requests.append(now)
        return True

rate_limiter = RateLimiter()

@cl.on_message
async def main(message: cl.Message):
    user_id = cl.user_session.get("id")
    
    if not rate_limiter.is_allowed(user_id):
        await cl.Message(
            content="⚠️ Too many requests. Please wait a moment."
        ).send()
        return
    
    # Process message...
```

### 3. Input Validation

```python
def validate_input(message: str) -> tuple[bool, str]:
    """Validate user input"""
    
    # Length check
    if len(message) > 1000:
        return False, "Message too long (max 1000 characters)"
    
    # Check for malicious patterns
    forbidden_patterns = [
        "eval(", "exec(", "__import__",
        "<script", "javascript:",
    ]
    
    message_lower = message.lower()
    for pattern in forbidden_patterns:
        if pattern in message_lower:
            return False, "Invalid input detected"
    
    return True, ""
```

### 4. HTTPS Setup

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

## 📊 Monitoring & Logging

### Setup Logging

```python
# logging_config.py
import logging
from logging.handlers import RotatingFileHandler

def setup_logging():
    logger = logging.getLogger("safar_travel")
    logger.setLevel(logging.INFO)
    
    # File handler
    file_handler = RotatingFileHandler(
        "logs/safar_travel.log",
        maxBytes=10_000_000,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(
        '%(levelname)s: %(message)s'
    ))
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()
```

### Add Analytics

```python
# analytics.py
import json
from datetime import datetime
from pathlib import Path

class Analytics:
    def __init__(self, log_file="logs/analytics.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(exist_ok=True)
    
    def log_event(self, event_type, data):
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(event) + '\n')
    
    def log_conversation(self, user_id, message_count, duration):
        self.log_event("conversation", {
            "user_id": user_id,
            "message_count": message_count,
            "duration_seconds": duration
        })
    
    def log_tool_usage(self, tool_name, success):
        self.log_event("tool_usage", {
            "tool": tool_name,
            "success": success
        })

analytics = Analytics()
```

### Health Check Endpoint

```python
# Add to chainlit_app.py
from datetime import datetime

@cl.endpoint
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }
```

## 🔄 Backup & Recovery

### Automated Backup Script

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup data directory
tar -czf "$BACKUP_DIR/data_$DATE.tar.gz" ./data

# Backup logs
tar -czf "$BACKUP_DIR/logs_$DATE.tar.gz" ./logs

# Keep only last 7 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

Add to crontab:
```bash
# Run daily at 2 AM
0 2 * * * /path/to/backup.sh
```

## 📈 Scaling Strategies

### Horizontal Scaling

Use load balancer (nginx, HAProxy) with multiple instances:

```nginx
upstream safar_travel {
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    
    location / {
        proxy_pass http://safar_travel;
    }
}
```

### Database Integration

Replace in-memory storage:

```python
# database.py
from sqlalchemy import create_engine, Column, String, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Ticket(Base):
    __tablename__ = 'tickets'
    
    ticket_id = Column(String, primary_key=True)
    origin = Column(String)
    destination = Column(String)
    travel_date = Column(String)
    passenger_name = Column(String)
    national_id = Column(String)
    phone = Column(String)
    price = Column(Integer)
    status = Column(String)
    booking_date = Column(DateTime)

# Initialize
engine = create_engine('postgresql://user:pass@localhost/safar_travel')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
```

### Caching Strategy

```python
from functools import lru_cache
import redis

# Simple caching
@lru_cache(maxsize=100)
def get_cached_search(query):
    return web_search(query)

# Redis caching
redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cached_knowledge_search(query):
    cache_key = f"kb:{query}"
    cached = redis_client.get(cache_key)
    
    if cached:
        return json.loads(cached)
    
    result = search_knowledge_base(query)
    redis_client.setex(cache_key, 3600, json.dumps(result))
    return result
```

## 🐛 Troubleshooting Production Issues

### Common Problems

1. **Memory Issues**
```bash
# Monitor memory
free -h
htop

# Restart service
sudo systemctl restart safar-travel
```

2. **High CPU Usage**
```bash
# Check processes
top
ps aux | grep chainlit

# Adjust workers
# Modify systemd service to limit resources
```

3. **API Rate Limits**
```python
# Implement exponential backoff
import time

def call_api_with_retry(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except RateLimitError:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise
```

### Log Analysis

```bash
# View recent errors
tail -n 100 logs/safar_travel.log | grep ERROR

# Count error types
grep ERROR logs/safar_travel.log | awk '{print $NF}' | sort | uniq -c

# Monitor in real-time
tail -f logs/safar_travel.log
```

## 📱 Mobile Deployment

### Progressive Web App (PWA)

Add `chainlit.md`:

```markdown
# Safar Travel

Add to your home screen for the best experience!
```

Create `public/manifest.json`:

```json
{
  "name": "Safar Travel",
  "short_name": "Safar",
  "description": "Iranian Travel Booking Assistant",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#0066cc",
  "icons": [
    {
      "src": "/public/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/public/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

## ✅ Pre-Launch Checklist

- [ ] API keys secured and tested
- [ ] Environment variables configured
- [ ] Knowledge base populated
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Backup system in place
- [ ] SSL certificate installed
- [ ] Rate limiting enabled
- [ ] Monitoring setup
- [ ] Documentation updated
- [ ] Load testing completed
- [ ] Security audit passed

---

**🚀 Ready to launch! Good luck with your deployment!**