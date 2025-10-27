"""Message list model for switching between chat contexts."""

import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from universal_chat_bot.models.base import UIModel

logger = logging.getLogger(__name__)


class ChatContext:
    """Represents a chat context (group, private chat, etc.)."""

    def __init__(
        self,
        name: str,
        context_type: str = "unknown",
        unread_count: int = 0,
        position: Optional[Tuple[int, int, int, int]] = None
    ):
        """
        Initialize a ChatContext.

        Args:
            name: Name of the chat context
            context_type: Type of context ('group', 'private', 'channel', etc.)
            unread_count: Number of unread messages
            position: Position in screenshot (x, y, width, height)
        """
        self.name = name
        self.context_type = context_type
        self.unread_count = unread_count
        self.position = position

    def to_dict(self) -> Dict[str, Any]:
        """Convert context to dictionary."""
        return {
            "name": self.name,
            "type": self.context_type,
            "unread_count": self.unread_count,
            "position": self.position
        }


class MessageListModel(UIModel):
    """Model for interacting with message/contact lists."""

    def __init__(self, *args, **kwargs):
        """Initialize the MessageListModel."""
        super().__init__(*args, **kwargs)
        self.list_region: Optional[Tuple[int, int, int, int]] = None
        self.current_contexts: List[ChatContext] = []

    def detect(self, screenshot: np.ndarray) -> bool:
        """
        Detect if a message list is present in the screenshot.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            True if message list detected, False otherwise
        """
        # This is a placeholder - actual implementation would need templates
        try:
            # Look for a list-like structure (multiple similar regions)
            text_regions = self.recognizer.detect_text_regions(screenshot)
            # If we find many text regions in a vertical arrangement, likely a list
            return len(text_regions) > 5
        except Exception as e:
            logger.error(f"Error detecting message list: {e}")
            return False

    def get_state(self, screenshot: np.ndarray) -> Dict[str, Any]:
        """
        Get the current state of the message list.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            Dictionary containing message list state
        """
        state = {
            "detected": self.detect(screenshot),
            "list_region": self.list_region,
            "contexts_count": len(self.current_contexts)
        }
        return state

    def set_list_region(self, x: int, y: int, width: int, height: int) -> None:
        """
        Set the region where the message list is displayed.

        Args:
            x: Left coordinate
            y: Top coordinate
            width: Width of list region
            height: Height of list region
        """
        self.list_region = (x, y, width, height)
        logger.info(f"Message list region set to {self.list_region}")

    def read_contexts(self, screenshot: np.ndarray) -> List[ChatContext]:
        """
        Read available chat contexts from the message list.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            List of ChatContext objects
        """
        if self.list_region is None:
            logger.warning("List region not configured")
            return []

        contexts = []
        try:
            x, y, w, h = self.list_region
            # Perform OCR on the list region
            text = self.recognizer.ocr_region(screenshot, x, y, w, h)
            
            # Split text into lines
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # Create ChatContext objects from lines
            for i, line in enumerate(lines):
                # Try to detect unread count (often in brackets or parentheses)
                unread = 0
                if '(' in line and ')' in line:
                    try:
                        unread_str = line[line.find('(')+1:line.find(')')]
                        unread = int(unread_str) if unread_str.isdigit() else 0
                        line = line[:line.find('(')].strip()
                    except:
                        pass
                
                contexts.append(ChatContext(
                    name=line,
                    unread_count=unread
                ))
            
            self.current_contexts = contexts
            logger.info(f"Found {len(contexts)} chat contexts")
        except Exception as e:
            logger.error(f"Error reading contexts: {e}")
        
        return contexts

    def switch_context(self, context_name: str, screenshot: Optional[np.ndarray] = None) -> bool:
        """
        Switch to a specific chat context.

        Args:
            context_name: Name of the context to switch to
            screenshot: Optional screenshot to search for context

        Returns:
            True if successful, False otherwise
        """
        if self.list_region is None:
            logger.error("List region not configured")
            return False

        try:
            # If screenshot provided, first read contexts to get positions
            if screenshot is not None:
                contexts = self.read_contexts(screenshot)
                # Find the matching context
                for ctx in contexts:
                    if context_name in ctx.name or ctx.name in context_name:
                        if ctx.position:
                            # Click on the context
                            x, y, w, h = ctx.position
                            center_x = x + w // 2
                            center_y = y + h // 2
                            self.simulator.click(center_x, center_y)
                            logger.info(f"Switched to context: {context_name}")
                            return True
            
            # Fallback: Try to find and click by searching the list region
            x, y, w, h = self.list_region
            # Click in the middle of list region and use keyboard to search
            center_x = x + w // 2
            center_y = y + h // 2
            self.simulator.click(center_x, center_y)
            self.simulator.wait(0.2)
            
            # Type to search (many chat apps support search)
            self.simulator.write(context_name)
            self.simulator.wait(0.5)
            self.simulator.press_key('enter')
            
            logger.info(f"Attempted to switch to context: {context_name}")
            return True
        except Exception as e:
            logger.error(f"Error switching context: {e}")
            return False

    def scroll_list(self, direction: str = "down", amount: int = 3) -> bool:
        """
        Scroll the message list.

        Args:
            direction: Scroll direction ('up' or 'down')
            amount: Amount to scroll (number of clicks)

        Returns:
            True if successful, False otherwise
        """
        if self.list_region is None:
            logger.error("List region not configured")
            return False

        try:
            x, y, w, h = self.list_region
            center_x = x + w // 2
            center_y = y + h // 2
            
            # Move mouse to list region
            self.simulator.move_to(center_x, center_y)
            
            # Scroll
            scroll_amount = amount if direction == "up" else -amount
            self.simulator.scroll(scroll_amount)
            
            logger.debug(f"Scrolled list {direction} by {amount}")
            return True
        except Exception as e:
            logger.error(f"Error scrolling list: {e}")
            return False
