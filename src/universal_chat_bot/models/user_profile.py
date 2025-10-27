"""User profile model for accessing user information."""

import logging
from typing import Dict, Any, Optional, Tuple
import numpy as np
from universal_chat_bot.models.base import UIModel

logger = logging.getLogger(__name__)


class UserProfile:
    """Represents user profile information."""

    def __init__(
        self,
        user_id: str = "",
        username: str = "",
        nickname: str = "",
        avatar_position: Optional[Tuple[int, int, int, int]] = None,
        additional_info: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize a UserProfile.

        Args:
            user_id: Unique user ID
            username: Username
            nickname: Display nickname
            avatar_position: Position of avatar in screenshot (x, y, width, height)
            additional_info: Additional profile information
        """
        self.user_id = user_id
        self.username = username
        self.nickname = nickname
        self.avatar_position = avatar_position
        self.additional_info = additional_info or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert profile to dictionary."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "nickname": self.nickname,
            "avatar_position": self.avatar_position,
            "additional_info": self.additional_info
        }


class UserProfileModel(UIModel):
    """Model for interacting with user profile cards."""

    def __init__(self, *args, **kwargs):
        """Initialize the UserProfileModel."""
        super().__init__(*args, **kwargs)
        self.profile_region: Optional[Tuple[int, int, int, int]] = None
        self.current_profile: Optional[UserProfile] = None

    def detect(self, screenshot: np.ndarray) -> bool:
        """
        Detect if a user profile card is present in the screenshot.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            True if profile card detected, False otherwise
        """
        # This is a placeholder - actual implementation would need templates
        try:
            # Look for profile-specific elements (e.g., avatar, labels)
            # This is a simple heuristic
            text_regions = self.recognizer.detect_text_regions(screenshot)
            # Profile cards typically have fewer, more structured text regions
            return 2 <= len(text_regions) <= 10
        except Exception as e:
            logger.error(f"Error detecting user profile: {e}")
            return False

    def get_state(self, screenshot: np.ndarray) -> Dict[str, Any]:
        """
        Get the current state of the user profile.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            Dictionary containing profile state
        """
        state = {
            "detected": self.detect(screenshot),
            "profile_region": self.profile_region,
            "has_profile": self.current_profile is not None
        }
        return state

    def set_profile_region(self, x: int, y: int, width: int, height: int) -> None:
        """
        Set the region where the profile card is displayed.

        Args:
            x: Left coordinate
            y: Top coordinate
            width: Width of profile region
            height: Height of profile region
        """
        self.profile_region = (x, y, width, height)
        logger.info(f"Profile region set to {self.profile_region}")

    def read_profile(self, screenshot: np.ndarray) -> Optional[UserProfile]:
        """
        Read user profile information from the screenshot.

        Args:
            screenshot: Screenshot to analyze

        Returns:
            UserProfile object or None if failed
        """
        if self.profile_region is None:
            logger.warning("Profile region not configured")
            return None

        try:
            x, y, w, h = self.profile_region
            # Perform OCR on the profile region
            text = self.recognizer.ocr_region(screenshot, x, y, w, h)
            
            # Parse the text to extract profile information
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            profile = UserProfile()
            
            # Try to extract common fields
            for line in lines:
                lower_line = line.lower()
                if 'id' in lower_line or 'uid' in lower_line:
                    # Extract user ID
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        profile.user_id = parts[1].strip()
                elif 'name' in lower_line or 'username' in lower_line:
                    # Extract username
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        profile.username = parts[1].strip()
                elif 'nickname' in lower_line or 'display' in lower_line:
                    # Extract nickname
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        profile.nickname = parts[1].strip()
                else:
                    # Store as additional info
                    if ':' in line:
                        key, value = line.split(':', 1)
                        profile.additional_info[key.strip()] = value.strip()
            
            # If no nickname but have username, use username as nickname
            if not profile.nickname and profile.username:
                profile.nickname = profile.username
            
            # If we have at least some info, consider it successful
            if profile.user_id or profile.username or profile.nickname:
                self.current_profile = profile
                logger.info(f"Read profile: {profile.nickname or profile.username}")
                return profile
            else:
                logger.warning("Could not extract profile information")
                return None
        except Exception as e:
            logger.error(f"Error reading profile: {e}")
            return None

    def open_profile(self, x: int, y: int) -> bool:
        """
        Open a user profile by clicking on a user element.

        Args:
            x: X coordinate to click
            y: Y coordinate to click

        Returns:
            True if successful, False otherwise
        """
        try:
            # Right-click to potentially open context menu with profile option
            self.simulator.right_click(x, y)
            self.simulator.wait(0.3)
            
            logger.info(f"Opened profile at ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Error opening profile: {e}")
            return False

    def close_profile(self) -> bool:
        """
        Close the profile card.

        Returns:
            True if successful, False otherwise
        """
        try:
            # Try pressing Escape to close
            self.simulator.press_key('esc')
            logger.info("Closed profile card")
            return True
        except Exception as e:
            logger.error(f"Error closing profile: {e}")
            return False
