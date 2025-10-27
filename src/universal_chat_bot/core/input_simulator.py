"""Input simulation functionality for keyboard and mouse operations."""

import logging
import time
from typing import Tuple, Optional
import pyautogui

logger = logging.getLogger(__name__)

# Configure pyautogui safety features
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.1  # Default pause between actions


class InputSimulator:
    """Simulates keyboard and mouse input to interact with applications."""

    def __init__(self, pause: float = 0.1):
        """
        Initialize the InputSimulator.

        Args:
            pause: Default pause duration between actions (seconds)
        """
        self.pause = pause
        pyautogui.PAUSE = pause

    def click(self, x: int, y: int, button: str = 'left', clicks: int = 1, interval: float = 0.0) -> bool:
        """
        Perform a mouse click at the specified position.

        Args:
            x: X coordinate
            y: Y coordinate
            button: Mouse button ('left', 'right', 'middle')
            clicks: Number of clicks
            interval: Interval between clicks (seconds)

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.click(x, y, clicks=clicks, interval=interval, button=button)
            logger.debug(f"Clicked at ({x}, {y}) with {button} button")
            return True
        except Exception as e:
            logger.error(f"Error clicking: {e}")
            return False

    def double_click(self, x: int, y: int) -> bool:
        """
        Perform a double click at the specified position.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            True if successful, False otherwise
        """
        return self.click(x, y, clicks=2, interval=0.1)

    def right_click(self, x: int, y: int) -> bool:
        """
        Perform a right click at the specified position.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            True if successful, False otherwise
        """
        return self.click(x, y, button='right')

    def move_to(self, x: int, y: int, duration: float = 0.0) -> bool:
        """
        Move the mouse to the specified position.

        Args:
            x: X coordinate
            y: Y coordinate
            duration: Duration of movement (seconds)

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.moveTo(x, y, duration=duration)
            logger.debug(f"Moved mouse to ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Error moving mouse: {e}")
            return False

    def drag_to(self, x: int, y: int, duration: float = 0.5, button: str = 'left') -> bool:
        """
        Drag the mouse to the specified position.

        Args:
            x: X coordinate
            y: Y coordinate
            duration: Duration of drag (seconds)
            button: Mouse button to hold ('left', 'right', 'middle')

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.dragTo(x, y, duration=duration, button=button)
            logger.debug(f"Dragged mouse to ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Error dragging mouse: {e}")
            return False

    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None) -> bool:
        """
        Scroll the mouse wheel.

        Args:
            clicks: Number of clicks to scroll (positive for up, negative for down)
            x: Optional X coordinate to scroll at
            y: Optional Y coordinate to scroll at

        Returns:
            True if successful, False otherwise
        """
        try:
            if x is not None and y is not None:
                pyautogui.scroll(clicks, x=x, y=y)
            else:
                pyautogui.scroll(clicks)
            logger.debug(f"Scrolled {clicks} clicks")
            return True
        except Exception as e:
            logger.error(f"Error scrolling: {e}")
            return False

    def type_text(self, text: str, interval: float = 0.0) -> bool:
        """
        Type text at the current cursor position.

        Args:
            text: Text to type
            interval: Interval between key presses (seconds)

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.typewrite(text, interval=interval)
            logger.debug(f"Typed text: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return False

    def write(self, text: str, interval: float = 0.0) -> bool:
        """
        Write text at the current cursor position (supports Unicode).

        Args:
            text: Text to write
            interval: Interval between characters (seconds)

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.write(text, interval=interval)
            logger.debug(f"Wrote text: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Error writing text: {e}")
            return False

    def press_key(self, key: str, presses: int = 1, interval: float = 0.0) -> bool:
        """
        Press a key or key combination.

        Args:
            key: Key name (e.g., 'enter', 'esc', 'a', 'ctrl', 'shift')
            presses: Number of times to press
            interval: Interval between presses (seconds)

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.press(key, presses=presses, interval=interval)
            logger.debug(f"Pressed key: {key}")
            return True
        except Exception as e:
            logger.error(f"Error pressing key: {e}")
            return False

    def hotkey(self, *keys: str) -> bool:
        """
        Press a combination of keys simultaneously.

        Args:
            *keys: Keys to press together (e.g., 'ctrl', 'c')

        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.hotkey(*keys)
            logger.debug(f"Pressed hotkey: {'+'.join(keys)}")
            return True
        except Exception as e:
            logger.error(f"Error pressing hotkey: {e}")
            return False

    def get_mouse_position(self) -> Tuple[int, int]:
        """
        Get the current mouse position.

        Returns:
            Tuple of (x, y) coordinates
        """
        return pyautogui.position()

    def screenshot(self, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[object]:
        """
        Take a screenshot.

        Args:
            region: Optional tuple of (left, top, width, height)

        Returns:
            PIL Image object or None if failed
        """
        try:
            if region:
                return pyautogui.screenshot(region=region)
            else:
                return pyautogui.screenshot()
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return None

    def wait(self, seconds: float) -> None:
        """
        Wait for a specified duration.

        Args:
            seconds: Duration to wait in seconds
        """
        time.sleep(seconds)
