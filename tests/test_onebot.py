"""Tests for OneBot protocol components."""

import pytest
from universal_chat_bot.onebot.models import (
    OneBotRequest,
    OneBotResponse,
    OneBotEvent,
    MessageSegment,
    MessageType,
)
from universal_chat_bot.onebot.adapter import OneBotAdapter
from universal_chat_bot.models import ChatWindowModel, MessageListModel
from universal_chat_bot.core import WindowManager, ImageRecognizer, InputSimulator


def test_message_segment_creation():
    """Test MessageSegment creation."""
    segment = MessageSegment(type="text", data={"text": "Hello"})
    assert segment.type == "text"
    assert segment.data["text"] == "Hello"


def test_onebot_request_creation():
    """Test OneBotRequest creation."""
    request = OneBotRequest(
        action="send_private_msg",
        params={"user_id": "123", "message": "Hello"}
    )
    assert request.action == "send_private_msg"
    assert request.params["user_id"] == "123"


def test_onebot_response_creation():
    """Test OneBotResponse creation."""
    response = OneBotResponse(
        status="ok",
        retcode=0,
        data={"message_id": "123"}
    )
    assert response.status == "ok"
    assert response.retcode == 0


def test_onebot_adapter_init():
    """Test OneBotAdapter initialization."""
    wm = WindowManager()
    ir = ImageRecognizer()
    sim = InputSimulator()
    
    chat_window = ChatWindowModel(wm, ir, sim)
    message_list = MessageListModel(wm, ir, sim)
    
    adapter = OneBotAdapter(chat_window, message_list)
    assert adapter is not None
    assert adapter.bot_id == "universal_bot"


def test_onebot_adapter_get_login_info():
    """Test get_login_info action."""
    wm = WindowManager()
    ir = ImageRecognizer()
    sim = InputSimulator()
    
    chat_window = ChatWindowModel(wm, ir, sim)
    message_list = MessageListModel(wm, ir, sim)
    
    adapter = OneBotAdapter(chat_window, message_list, bot_id="test_bot")
    
    request = OneBotRequest(action="get_login_info")
    response = adapter.handle_request(request)
    
    assert response.status == "ok"
    assert response.retcode == 0
    assert response.data["user_id"] == "test_bot"
