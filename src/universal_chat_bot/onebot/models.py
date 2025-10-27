"""OneBot protocol data models."""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from enum import Enum


class MessageType(str, Enum):
    """Message types in OneBot protocol."""
    PRIVATE = "private"
    GROUP = "group"
    CHANNEL = "channel"


class MessageSegmentType(str, Enum):
    """Message segment types."""
    TEXT = "text"
    IMAGE = "image"
    AT = "at"
    FACE = "face"
    REPLY = "reply"


class MessageSegment(BaseModel):
    """OneBot message segment."""
    type: str
    data: Dict[str, Any] = Field(default_factory=dict)


class OneBotMessage(BaseModel):
    """OneBot message format."""
    message_type: MessageType
    message_id: Optional[str] = None
    user_id: str
    group_id: Optional[str] = None
    message: List[MessageSegment]
    raw_message: str
    time: int
    sender: Dict[str, Any] = Field(default_factory=dict)


class OneBotRequest(BaseModel):
    """OneBot API request format."""
    action: str
    params: Dict[str, Any] = Field(default_factory=dict)
    echo: Optional[str] = None


class OneBotResponse(BaseModel):
    """OneBot API response format."""
    status: str  # "ok" or "failed"
    retcode: int  # 0 for success
    data: Optional[Any] = None
    echo: Optional[str] = None
    message: Optional[str] = None


class OneBotEvent(BaseModel):
    """OneBot event format."""
    time: int
    self_id: str
    post_type: str  # "message", "notice", "request", "meta_event"
    
    # Message event fields
    message_type: Optional[MessageType] = None
    sub_type: Optional[str] = None
    message_id: Optional[str] = None
    user_id: Optional[str] = None
    message: Optional[List[MessageSegment]] = None
    raw_message: Optional[str] = None
    font: Optional[int] = None
    sender: Optional[Dict[str, Any]] = None
    
    # Group fields
    group_id: Optional[str] = None
    
    # Notice event fields
    notice_type: Optional[str] = None
    
    # Request event fields
    request_type: Optional[str] = None
    
    # Meta event fields
    meta_event_type: Optional[str] = None
