"""Base interface model for UI components."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import numpy as np
from universal_chat_bot.core.window_manager import WindowManager
from universal_chat_bot.core.image_recognition import ImageRecognizer
from universal_chat_bot.core.input_simulator import InputSimulator


class UIModel(ABC):
    """Base class for UI component models."""

    def __init__(
        self,
        window_manager: WindowManager,
        recognizer: ImageRecognizer,
        simulator: InputSimulator
    ):
        """
        Initialize the UI model.

        Args:
            window_manager: Window manager instance
            recognizer: Image recognizer instance
            simulator: Input simulator instance
        """
        self.window_manager = window_manager
        self.recognizer = recognizer
        self.simulator = simulator

    @abstractmethod
    def detect(self, screenshot: np.ndarray) -> bool:
        """
        Detect if this UI component is present in the screenshot.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            True if detected, False otherwise
        """
        pass

    @abstractmethod
    def get_state(self, screenshot: np.ndarray) -> Dict[str, Any]:
        """
        Get the current state of this UI component.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            Dictionary containing state information
        """
        pass
