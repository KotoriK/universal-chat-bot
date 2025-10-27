"""Core window management functionality for detecting and capturing windows."""

import logging
from typing import Optional, Tuple, List
import numpy as np
from PIL import Image

try:
    import pygetwindow as gw
except ImportError:
    gw = None

logger = logging.getLogger(__name__)


class WindowManager:
    """Manages window detection, selection, and screen capture operations."""

    def __init__(self):
        """Initialize the WindowManager."""
        if gw is None:
            logger.warning("pygetwindow not available, window detection may be limited")
        self.current_window = None

    def find_window_by_title(self, title: str, exact: bool = False) -> Optional[object]:
        """
        Find a window by its title.

        Args:
            title: The window title to search for
            exact: If True, match exact title; if False, match partial title

        Returns:
            Window object if found, None otherwise
        """
        if gw is None:
            logger.error("Window detection not available")
            return None

        try:
            windows = gw.getWindowsWithTitle(title)
            if windows:
                if exact:
                    for window in windows:
                        if window.title == title:
                            return window
                else:
                    return windows[0]
            logger.warning(f"No window found with title: {title}")
            return None
        except Exception as e:
            logger.error(f"Error finding window: {e}")
            return None

    def list_windows(self) -> List[str]:
        """
        List all available window titles.

        Returns:
            List of window titles
        """
        if gw is None:
            return []

        try:
            return [w.title for w in gw.getAllWindows() if w.title]
        except Exception as e:
            logger.error(f"Error listing windows: {e}")
            return []

    def activate_window(self, window: object) -> bool:
        """
        Activate (bring to front) the specified window.

        Args:
            window: Window object to activate

        Returns:
            True if successful, False otherwise
        """
        try:
            if hasattr(window, 'activate'):
                window.activate()
                self.current_window = window
                return True
            return False
        except Exception as e:
            logger.error(f"Error activating window: {e}")
            return False

    def get_window_rect(self, window: Optional[object] = None) -> Optional[Tuple[int, int, int, int]]:
        """
        Get the rectangle (position and size) of a window.

        Args:
            window: Window object, or None to use current window

        Returns:
            Tuple of (left, top, width, height) or None if not available
        """
        target = window or self.current_window
        if target is None:
            return None

        try:
            return (target.left, target.top, target.width, target.height)
        except Exception as e:
            logger.error(f"Error getting window rect: {e}")
            return None

    def capture_window(self, window: Optional[object] = None) -> Optional[np.ndarray]:
        """
        Capture a screenshot of the specified window.

        Args:
            window: Window object, or None to use current window

        Returns:
            Screenshot as numpy array (BGR format) or None if failed
        """
        rect = self.get_window_rect(window)
        if rect is None:
            return None

        try:
            from PIL import ImageGrab
            left, top, width, height = rect
            screenshot = ImageGrab.grab(bbox=(left, top, left + width, top + height))
            # Convert PIL image to numpy array in BGR format (OpenCV format)
            return np.array(screenshot)[:, :, ::-1].copy()
        except Exception as e:
            logger.error(f"Error capturing window: {e}")
            return None

    def capture_region(self, x: int, y: int, width: int, height: int) -> Optional[np.ndarray]:
        """
        Capture a specific region of the screen.

        Args:
            x: Left coordinate
            y: Top coordinate
            width: Width of region
            height: Height of region

        Returns:
            Screenshot as numpy array (BGR format) or None if failed
        """
        try:
            from PIL import ImageGrab
            screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
            # Convert PIL image to numpy array in BGR format (OpenCV format)
            return np.array(screenshot)[:, :, ::-1].copy()
        except Exception as e:
            logger.error(f"Error capturing region: {e}")
            return None
