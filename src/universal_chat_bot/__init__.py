"""Universal Chat Bot - A screen automation based chat bot with OneBot protocol support."""

__version__ = "0.1.0"
__author__ = "Universal Chat Bot Contributors"

from universal_chat_bot.core.window_manager import WindowManager
from universal_chat_bot.core.image_recognition import ImageRecognizer
from universal_chat_bot.core.input_simulator import InputSimulator

__all__ = [
    "WindowManager",
    "ImageRecognizer",
    "InputSimulator",
]
