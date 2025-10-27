"""OneBot protocol adapter."""

import logging
import time
from typing import Optional, Dict, Any, List, Callable
from universal_chat_bot.onebot.models import (
    OneBotMessage,
    OneBotRequest,
    OneBotResponse,
    OneBotEvent,
    MessageSegment,
    MessageType,
)
from universal_chat_bot.models.chat_window import ChatWindowModel, Message
from universal_chat_bot.models.message_list import MessageListModel

logger = logging.getLogger(__name__)


class OneBotAdapter:
    """Adapter to convert between chat bot operations and OneBot protocol."""

    def __init__(
        self,
        chat_window: ChatWindowModel,
        message_list: MessageListModel,
        bot_id: str = "universal_bot"
    ):
        """
        Initialize the OneBot adapter.

        Args:
            chat_window: Chat window model instance
            message_list: Message list model instance
            bot_id: Bot self ID
        """
        self.chat_window = chat_window
        self.message_list = message_list
        self.bot_id = bot_id
        self.event_handlers: List[Callable] = []

    def register_event_handler(self, handler: Callable) -> None:
        """
        Register an event handler callback.

        Args:
            handler: Callback function to handle events
        """
        self.event_handlers.append(handler)

    def handle_request(self, request: OneBotRequest) -> OneBotResponse:
        """
        Handle an OneBot API request.

        Args:
            request: OneBot request object

        Returns:
            OneBot response object
        """
        try:
            action = request.action
            params = request.params

            if action == "send_private_msg":
                return self._handle_send_private_msg(params)
            elif action == "send_group_msg":
                return self._handle_send_group_msg(params)
            elif action == "send_msg":
                return self._handle_send_msg(params)
            elif action == "get_msg":
                return self._handle_get_msg(params)
            elif action == "get_login_info":
                return self._handle_get_login_info(params)
            elif action == "get_group_list":
                return self._handle_get_group_list(params)
            elif action == "get_friend_list":
                return self._handle_get_friend_list(params)
            else:
                return OneBotResponse(
                    status="failed",
                    retcode=1404,
                    message=f"Unknown action: {action}",
                    echo=request.echo
                )
        except Exception as e:
            logger.error(f"Error handling request: {e}")
            return OneBotResponse(
                status="failed",
                retcode=1500,
                message=str(e),
                echo=request.echo
            )

    def _handle_send_msg(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle send_msg action."""
        message_type = params.get("message_type", "private")
        
        if message_type == "group":
            return self._handle_send_group_msg(params)
        else:
            return self._handle_send_private_msg(params)

    def _handle_send_private_msg(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle send_private_msg action."""
        user_id = params.get("user_id")
        message = params.get("message", "")
        
        # Convert message to plain text if it's a list of segments
        if isinstance(message, list):
            message = self._segments_to_text(message)
        
        # Switch to the private chat context (if needed)
        # This is a simplified implementation
        
        # Send the message
        success = self.chat_window.send_message(message)
        
        if success:
            return OneBotResponse(
                status="ok",
                retcode=0,
                data={"message_id": str(int(time.time() * 1000))}
            )
        else:
            return OneBotResponse(
                status="failed",
                retcode=1500,
                message="Failed to send message"
            )

    def _handle_send_group_msg(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle send_group_msg action."""
        group_id = params.get("group_id")
        message = params.get("message", "")
        
        # Convert message to plain text if it's a list of segments
        if isinstance(message, list):
            message = self._segments_to_text(message)
        
        # Switch to the group chat context (if needed)
        # This is a simplified implementation
        
        # Send the message
        success = self.chat_window.send_message(message)
        
        if success:
            return OneBotResponse(
                status="ok",
                retcode=0,
                data={"message_id": str(int(time.time() * 1000))}
            )
        else:
            return OneBotResponse(
                status="failed",
                retcode=1500,
                message="Failed to send message"
            )

    def _handle_get_msg(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle get_msg action."""
        message_id = params.get("message_id")
        
        # This would require message caching, which is not implemented yet
        return OneBotResponse(
            status="failed",
            retcode=1404,
            message="Message not found in cache"
        )

    def _handle_get_login_info(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle get_login_info action."""
        return OneBotResponse(
            status="ok",
            retcode=0,
            data={
                "user_id": self.bot_id,
                "nickname": "Universal Bot"
            }
        )

    def _handle_get_group_list(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle get_group_list action."""
        # This would require reading from message list
        # Simplified implementation
        return OneBotResponse(
            status="ok",
            retcode=0,
            data=[]
        )

    def _handle_get_friend_list(self, params: Dict[str, Any]) -> OneBotResponse:
        """Handle get_friend_list action."""
        # This would require reading from message list
        # Simplified implementation
        return OneBotResponse(
            status="ok",
            retcode=0,
            data=[]
        )

    def _segments_to_text(self, segments: List[Dict[str, Any]]) -> str:
        """
        Convert message segments to plain text.

        Args:
            segments: List of message segments

        Returns:
            Plain text string
        """
        text_parts = []
        for segment in segments:
            if isinstance(segment, dict):
                seg_type = segment.get("type", "text")
                if seg_type == "text":
                    text_parts.append(segment.get("data", {}).get("text", ""))
                elif seg_type == "at":
                    qq = segment.get("data", {}).get("qq", "")
                    text_parts.append(f"@{qq}")
                # Add more segment type handling as needed
        return "".join(text_parts)

    def message_to_onebot(self, message: Message, message_type: MessageType = MessageType.PRIVATE) -> OneBotEvent:
        """
        Convert internal Message to OneBot event.

        Args:
            message: Internal message object
            message_type: Type of message

        Returns:
            OneBot event object
        """
        segments = [
            MessageSegment(
                type="text",
                data={"text": message.content}
            )
        ]
        
        event = OneBotEvent(
            time=int(time.time()),
            self_id=self.bot_id,
            post_type="message",
            message_type=message_type,
            sub_type="normal",
            message_id=str(int(time.time() * 1000)),
            user_id=message.sender or "unknown",
            message=segments,
            raw_message=message.content,
            sender={
                "user_id": message.sender or "unknown",
                "nickname": message.sender or "Unknown User",
            }
        )
        
        return event

    def dispatch_event(self, event: OneBotEvent) -> None:
        """
        Dispatch an event to registered handlers.

        Args:
            event: Event to dispatch
        """
        for handler in self.event_handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Error in event handler: {e}")
