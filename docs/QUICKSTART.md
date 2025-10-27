# Quick Start Guide

This guide will help you get started with Universal Chat Bot.

## Prerequisites

- Python 3.8 or higher
- A chat application installed (e.g., WeChat, QQ, Telegram)
- For OCR functionality: Tesseract OCR installed on your system

### Installing Tesseract OCR

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Windows:**
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation

1. Clone the repository:
```bash
git clone https://github.com/KotoriK/universal-chat-bot.git
cd universal-chat-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the package:
```bash
pip install -e .
```

## Configuration

1. Create a configuration file:
```bash
python -m universal_chat_bot.bot --create-config my_config.yaml
```

2. Open your chat application and edit the generated config file with proper coordinates.

## Running the Bot

```bash
python -m universal_chat_bot.bot my_config.yaml
```

The bot will start HTTP and WebSocket servers:
- HTTP API: http://localhost:5700
- WebSocket: ws://localhost:6700

## Testing the API

```bash
# Get bot info
curl http://localhost:5700/get_login_info

# Send a message
curl -X POST http://localhost:5700/send_private_msg \
  -H "Content-Type: application/json" \
  -d '{"user_id": "friend_name", "message": "Hello!"}'
```
