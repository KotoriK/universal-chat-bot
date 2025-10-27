"""Chat window model for reading and sending messages."""

import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from universal_chat_bot.models.base import UIModel

logger = logging.getLogger(__name__)


class Message:
    """Represents a chat message."""

    def __init__(
        self,
        content: str,
        sender: str = "",
        timestamp: str = "",
        position: Optional[Tuple[int, int, int, int]] = None
    ):
        """
        Initialize a Message.

        Args:
            content: Message text content
            sender: Sender name/ID
            timestamp: Message timestamp
            position: Position in screenshot (x, y, width, height)
        """
        self.content = content
        self.sender = sender
        self.timestamp = timestamp
        self.position = position

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "content": self.content,
            "sender": self.sender,
            "timestamp": self.timestamp,
            "position": self.position
        }


class ChatWindowModel(UIModel):
    """Model for interacting with chat windows."""

    def __init__(self, *args, **kwargs):
        """Initialize the ChatWindowModel."""
        super().__init__(*args, **kwargs)
        self.message_region: Optional[Tuple[int, int, int, int]] = None
        self.input_region: Optional[Tuple[int, int, int, int]] = None
        self.send_button_position: Optional[Tuple[int, int]] = None

    def detect(self, screenshot: np.ndarray) -> bool:
        """
        Detect if a chat window is present in the screenshot.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            True if chat window detected, False otherwise
        """
        # Look for common chat window elements
        # This is a placeholder - actual implementation would need templates
        try:
            # Try to detect text regions that might be messages
            text_regions = self.recognizer.detect_text_regions(screenshot)
            # If we find multiple text regions, likely a chat window
            return len(text_regions) > 2
        except Exception as e:
            logger.error(f"Error detecting chat window: {e}")
            return False

    def get_state(self, screenshot: np.ndarray) -> Dict[str, Any]:
        """
        Get the current state of the chat window.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            Dictionary containing chat window state
        """
        state = {
            "detected": self.detect(screenshot),
            "message_region": self.message_region,
            "input_region": self.input_region,
        }
        return state

    def set_regions(
        self,
        message_region: Tuple[int, int, int, int],
        input_region: Tuple[int, int, int, int],
        send_button_position: Tuple[int, int]
    ) -> None:
        """
        Set the regions for message display, input, and send button.

        Args:
            message_region: (x, y, width, height) of message display area
            input_region: (x, y, width, height) of message input area
            send_button_position: (x, y) of send button
        """
        self.message_region = message_region
        self.input_region = input_region
        self.send_button_position = send_button_position
        logger.info("Chat window regions configured")

    def read_messages(self, screenshot: np.ndarray, max_messages: int = 10) -> List[Message]:
        """
        Read messages from the chat window.

        Args:
            screenshot: Screenshot to analyze
            max_messages: Maximum number of messages to read

        Returns:
            List of Message objects
        """
        if self.message_region is None:
            logger.warning("Message region not configured")
            return []

        messages = []
        try:
            x, y, w, h = self.message_region
            # Perform OCR on the message region
            text = self.recognizer.ocr_region(screenshot, x, y, w, h)
            
            # Split text into lines (simple approach)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # Create Message objects from lines
            for line in lines[:max_messages]:
                # Try to parse sender and content (format: "Sender: Message")
                if ': ' in line:
                    parts = line.split(': ', 1)
                    sender = parts[0]
                    content = parts[1] if len(parts) > 1 else ""
                else:
                    sender = ""
                    content = line
                
                messages.append(Message(content=content, sender=sender))
            
            logger.info(f"Read {len(messages)} messages")
        except Exception as e:
            logger.error(f"Error reading messages: {e}")
        
        return messages

    def send_message(self, text: str, press_enter: bool = True) -> bool:
        """
        Send a message in the chat window.

        Args:
            text: Message text to send
            press_enter: Whether to press Enter after typing

        Returns:
            True if successful, False otherwise
        """
        if self.input_region is None:
            logger.error("Input region not configured")
            return False

        try:
            # Click on input region to focus
            x, y, w, h = self.input_region
            center_x = x + w // 2
            center_y = y + h // 2
            self.simulator.click(center_x, center_y)
            self.simulator.wait(0.2)
            
            # Type the message
            self.simulator.write(text)
            self.simulator.wait(0.2)
            
            # Send the message
            if press_enter:
                self.simulator.press_key('enter')
            elif self.send_button_position:
                self.simulator.click(*self.send_button_position)
            
            logger.info(f"Sent message: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False

    def clear_input(self) -> bool:
        """
        Clear the input field.

        Returns:
            True if successful, False otherwise
        """
        if self.input_region is None:
            logger.error("Input region not configured")
            return False

        try:
            # Click on input region
            x, y, w, h = self.input_region
            center_x = x + w // 2
            center_y = y + h // 2
            self.simulator.click(center_x, center_y)
            self.simulator.wait(0.1)
            
            # Select all and delete
            self.simulator.hotkey('ctrl', 'a')
            self.simulator.press_key('delete')
            
            logger.debug("Cleared input field")
            return True
        except Exception as e:
            logger.error(f"Error clearing input: {e}")
            return False
