# Architecture Documentation

## Overview

Universal Chat Bot is a screen automation-based chat bot that uses computer vision and input simulation to interact with chat applications. It implements the OneBot v11 protocol for seamless integration with existing bot frameworks.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     External Systems                         │
│  (Bot Frameworks, API Clients via HTTP/WebSocket)           │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    │ OneBot Protocol
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                  OneBot Layer                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ HTTP Server  │  │  WS Server   │  │   Adapter    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    │ Internal API
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                   UI Models Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Chat Window  │  │Message List  │  │User Profile  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    │ Core API
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                   Core Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │Window Manager│  │Image Recogn. │  │Input Simul.  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    │ OS API
                    │
┌───────────────────▼─────────────────────────────────────────┐
│              Operating System & Chat Application             │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Core Layer (`universal_chat_bot.core`)

The lowest layer that interfaces with the operating system.

#### WindowManager
- **Purpose**: Window detection, activation, and screen capture
- **Dependencies**: `pygetwindow`, `PIL`
- **Key Methods**:
  - `find_window_by_title()`: Locate chat application window
  - `activate_window()`: Bring window to foreground
  - `capture_window()`: Take screenshot of window
  - `capture_region()`: Capture specific screen region

#### ImageRecognizer
- **Purpose**: Computer vision for UI state detection
- **Dependencies**: `opencv-python`, `pytesseract`
- **Key Methods**:
  - `load_template()`: Load template images for matching
  - `find_template()`: Locate UI elements by template matching
  - `ocr_region()`: Extract text from screen regions
  - `detect_text_regions()`: Find areas likely containing text

#### InputSimulator
- **Purpose**: Simulate keyboard and mouse input
- **Dependencies**: `pyautogui`
- **Key Methods**:
  - `click()`, `double_click()`, `right_click()`: Mouse operations
  - `move_to()`, `drag_to()`: Mouse movement
  - `type_text()`, `write()`: Text input
  - `press_key()`, `hotkey()`: Keyboard operations
  - `scroll()`: Mouse wheel scrolling

### 2. UI Models Layer (`universal_chat_bot.models`)

Provides abstraction for different UI components of chat applications.

#### Base Model (`UIModel`)
- Abstract base class for all UI models
- Defines common interface: `detect()` and `get_state()`

#### ChatWindowModel
- **Purpose**: Interact with chat windows (read/send messages)
- **Configuration**: Message region, input region, send button position
- **Key Methods**:
  - `read_messages()`: Extract messages from chat window using OCR
  - `send_message()`: Type and send a message
  - `clear_input()`: Clear input field

#### MessageListModel
- **Purpose**: Navigate between different chat contexts
- **Configuration**: List region coordinates
- **Key Methods**:
  - `read_contexts()`: Get list of available chats
  - `switch_context()`: Navigate to specific chat
  - `scroll_list()`: Scroll through chat list

#### UserProfileModel
- **Purpose**: Access user profile information
- **Configuration**: Profile card region
- **Key Methods**:
  - `read_profile()`: Extract profile information using OCR
  - `open_profile()`: Open user profile card
  - `close_profile()`: Close profile card

### 3. OneBot Layer (`universal_chat_bot.onebot`)

Implements the OneBot v11 protocol for bot framework integration.

#### Models
- **Purpose**: Define OneBot protocol data structures
- **Key Classes**:
  - `OneBotMessage`: Message format
  - `OneBotEvent`: Event format (messages, notices, requests)
  - `OneBotRequest`: API request format
  - `OneBotResponse`: API response format
  - `MessageSegment`: Message component (text, image, at, etc.)

#### Adapter
- **Purpose**: Convert between internal operations and OneBot protocol
- **Key Methods**:
  - `handle_request()`: Process OneBot API requests
  - `message_to_onebot()`: Convert internal Message to OneBot format
  - `dispatch_event()`: Send events to registered handlers
  - Action handlers: `send_msg`, `get_login_info`, `get_group_list`, etc.

#### HTTP Server
- **Purpose**: HTTP API endpoint for OneBot protocol
- **Framework**: FastAPI
- **Default Port**: 5700
- **Endpoints**:
  - `GET /`: Server information
  - `POST /{action}`: Dynamic action endpoints
  - `GET /get_login_info`: Bot information

#### WebSocket Server
- **Purpose**: WebSocket server for real-time communication
- **Framework**: `websockets`
- **Default Port**: 6700
- **Features**:
  - Bidirectional communication
  - Event broadcasting to all connected clients
  - Request/response handling

### 4. Configuration System (`universal_chat_bot.utils`)

#### Config
- **Purpose**: Centralized configuration management
- **Format**: YAML
- **Key Features**:
  - Default configuration with sensible defaults
  - File-based configuration loading
  - Hierarchical key access (dot notation)
  - Configuration merging
  - Example config generation

### 5. Main Bot Class (`universal_chat_bot.bot`)

#### UniversalChatBot
- **Purpose**: Orchestrate all components
- **Responsibilities**:
  - Initialize all core components and models
  - Load and apply configuration
  - Set up OneBot servers
  - Provide main entry point

## Data Flow

### Receiving Messages (not yet implemented)

```
Chat Application → Screen Capture → Image Recognition
                                    ↓
                         Extract Messages (OCR)
                                    ↓
                         Convert to Internal Format
                                    ↓
                         OneBot Adapter
                                    ↓
                    Broadcast as OneBot Event
                                    ↓
                         WebSocket Clients
```

### Sending Messages

```
External Client → HTTP/WS Request → OneBot Adapter
                                         ↓
                              Parse & Validate
                                         ↓
                              ChatWindowModel
                                         ↓
                         Click Input Field
                                         ↓
                         Type Message
                                         ↓
                    Click Send or Press Enter
                                         ↓
                         Return Response
```

## Configuration Flow

```
config.yaml → Config.load_from_file()
                      ↓
           Merge with Defaults
                      ↓
        UniversalChatBot.setup()
                      ↓
         ┌────────────┴────────────┐
         ↓                         ↓
   Configure Models         Configure Servers
   (regions, templates)     (ports, hosts)
```

## Design Principles

1. **Separation of Concerns**: Each layer has a specific responsibility
2. **Abstraction**: UI models abstract away implementation details
3. **Configurability**: All regions and settings are configurable
4. **Extensibility**: Easy to add new UI models or recognition methods
5. **Protocol Compliance**: Full OneBot v11 protocol implementation
6. **Error Handling**: Graceful degradation and logging

## Technology Stack

### Core Dependencies
- **opencv-python**: Image processing and template matching
- **numpy**: Array operations for image data
- **pillow**: Image handling and screen capture
- **pyautogui**: Cross-platform GUI automation
- **pytesseract**: OCR for text extraction
- **pygetwindow**: Window management

### OneBot Protocol
- **fastapi**: HTTP API framework
- **uvicorn**: ASGI server
- **websockets**: WebSocket implementation
- **pydantic**: Data validation and modeling

### Configuration & Utilities
- **pyyaml**: YAML configuration parsing

## Extension Points

### Adding New UI Models

1. Inherit from `UIModel` base class
2. Implement `detect()` and `get_state()` methods
3. Add model-specific methods
4. Register with main bot class

### Adding New Recognition Methods

1. Extend `ImageRecognizer` class
2. Implement new recognition algorithm
3. Add configuration options
4. Update UI models to use new method

### Adding New OneBot Actions

1. Add action handler in `OneBotAdapter`
2. Implement action logic using UI models
3. Return appropriate `OneBotResponse`
4. Document new action

## Performance Considerations

1. **Screen Capture**: Can be CPU-intensive, consider capture rate limits
2. **OCR**: Slow for large regions, optimize region sizes
3. **Template Matching**: Fast for small templates, cache templates
4. **Input Simulation**: Add appropriate delays to mimic human behavior

## Security Considerations

1. **API Access**: Consider authentication for HTTP/WS servers
2. **Configuration**: Protect config files containing sensitive data
3. **Screen Capture**: Be aware of capturing sensitive information
4. **Input Simulation**: Use safety features (FAILSAFE) to prevent accidents

## Future Enhancements

1. **Event Monitoring**: Active monitoring for new messages
2. **Advanced Recognition**: Deep learning models for better UI detection
3. **Multi-Application Support**: Pre-configured profiles for popular apps
4. **Plugin System**: Allow custom extensions
5. **Performance Optimization**: Caching, async operations
6. **Enhanced Security**: Authentication, encryption for API access
