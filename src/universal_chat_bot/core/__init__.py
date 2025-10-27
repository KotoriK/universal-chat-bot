"""Core module initialization."""

from universal_chat_bot.core.window_manager import WindowManager
from universal_chat_bot.core.image_recognition import ImageRecognizer
from universal_chat_bot.core.input_simulator import InputSimulator

__all__ = [
    "WindowManager",
    "ImageRecognizer",
    "InputSimulator",
]
