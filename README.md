# Universal Chat Bot

通过屏幕截图与键鼠输入模拟，模仿真人操作聊天软件，读取消息与发送消息。

A universal chat bot that uses screen capture and keyboard/mouse input simulation to mimic human interaction with chat applications, supporting message reading and sending.

## Features / 功能特性

- **Window Automation / 窗口自动化**: Detect and control chat application windows
- **Image Recognition / 图像识别**: Template matching and OCR for UI state detection
- **Input Simulation / 输入模拟**: Keyboard and mouse automation for natural interaction
- **UI Modeling / 界面建模**: Abstraction layers for chat windows, message lists, and user profiles
- **OneBot Protocol / OneBot协议**: Standard bot protocol implementation for easy integration

## Architecture / 架构

The project consists of several key modules:

### Core Modules / 核心模块

- **window_manager**: Window detection and screen capture
- **image_recognition**: Template matching and OCR capabilities
- **input_simulator**: Keyboard and mouse input simulation

### UI Models / 界面模型

- **chat_window**: Read and send messages in chat windows
- **message_list**: Navigate between different chat contexts
- **user_profile**: Access user information

### OneBot Protocol / OneBot协议

- **adapter**: Convert between internal operations and OneBot protocol
- **http_server**: HTTP API server (port 5700 by default)
- **websocket_server**: WebSocket server (port 6700 by default)

## Installation / 安装

```bash
# Clone the repository
git clone https://github.com/KotoriK/universal-chat-bot.git
cd universal-chat-bot

# Install dependencies
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

## Configuration / 配置

Create a configuration file (YAML format):

```bash
python -m universal_chat_bot.bot --create-config config.yaml
```

Edit `config.yaml` to configure:

- Chat application window title
- UI regions (message area, input field, etc.)
- Template images for recognition
- OneBot server settings
- OCR language settings

Example configuration:

```yaml
bot:
  id: "my_bot"
  name: "My Chat Bot"

window:
  title: "WeChat"  # Or "QQ", "Telegram", etc.
  exact_match: false

regions:
  chat_window:
    message: [100, 100, 500, 400]  # [x, y, width, height]
    input: [100, 520, 500, 80]
    send_button: [620, 540]  # [x, y]

onebot:
  http:
    enabled: true
    host: "0.0.0.0"
    port: 5700
  websocket:
    enabled: true
    host: "0.0.0.0"
    port: 6700
```

## Usage / 使用

### Running the Bot / 运行机器人

```bash
# With configuration file
python -m universal_chat_bot.bot config.yaml

# Or using the installed package
universal-chat-bot config.yaml
```

### Using the OneBot API / 使用OneBot API

The bot implements the OneBot v11 protocol, allowing integration with various bot frameworks.

#### HTTP API Example:

```bash
# Send a message
curl -X POST http://localhost:5700/send_private_msg \
  -H "Content-Type: application/json" \
  -d '{"user_id": "123456", "message": "Hello!"}'

# Get bot info
curl http://localhost:5700/get_login_info
```

#### WebSocket Connection:

```python
import websocket
import json

ws = websocket.create_connection("ws://localhost:6700")

# Send a message
request = {
    "action": "send_private_msg",
    "params": {
        "user_id": "123456",
        "message": "Hello from WebSocket!"
    }
}
ws.send(json.dumps(request))

# Receive events
while True:
    message = ws.recv()
    event = json.loads(message)
    print(f"Received event: {event}")
```

## Development / 开发

### Project Structure / 项目结构

```
universal-chat-bot/
├── src/
│   └── universal_chat_bot/
│       ├── core/              # Core automation modules
│       │   ├── window_manager.py
│       │   ├── image_recognition.py
│       │   └── input_simulator.py
│       ├── models/            # UI model interfaces
│       │   ├── chat_window.py
│       │   ├── message_list.py
│       │   └── user_profile.py
│       ├── onebot/            # OneBot protocol
│       │   ├── adapter.py
│       │   ├── http_server.py
│       │   └── websocket_server.py
│       ├── utils/             # Utilities
│       │   └── config.py
│       └── bot.py             # Main bot class
├── tests/                     # Test files
├── pyproject.toml            # Project configuration
└── README.md                 # This file
```

### Running Tests / 运行测试

```bash
pytest
```

### Code Style / 代码风格

```bash
# Format code
black src/

# Check style
flake8 src/
```

## References / 参考项目

This project draws inspiration from:

- [MaaFramework](https://github.com/MaaXYZ/MaaFramework) - Automation testing framework
- [wxauto](https://github.com/cluic/wxauto) - WeChat automation tool
- [OneBot](https://onebot.dev/) - Standardized bot protocol

## License / 许可证

MIT License

## Contributing / 贡献

Contributions are welcome! Please feel free to submit a Pull Request.

## Notes / 注意事项

- This tool is for educational and research purposes
- Ensure compliance with the terms of service of chat applications
- Use responsibly and ethically
- Some features may require specific permissions or settings in the target application
