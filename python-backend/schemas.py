from pydantic import BaseModel, Field
from typing import List, Optional
import enum


class MessageContentType(str, enum.Enum):
    TEXT = "text"
    TOOL = "tool"
    IMAGE = "image"
    CODE = "code"
    TABLE = "table"
    LINK = "link"
    FILE = "file"
    AUDIO = "audio"
    VIDEO = "video"
    REASONING = "reasoning"


class ImageContent(BaseModel):
    data: str
    mime_type: str = Field(..., alias="mimeType")

    class Config:
        populate_by_name = True


class MessageContent(BaseModel):
    type: MessageContentType = MessageContentType.TEXT
    content: str = ""
    image_contents: Optional[List[ImageContent]] = Field(None, alias="imageContents")
    tool_id: Optional[str] = Field(None, alias="toolId")
    too_result: Optional[str] = Field(None, alias="tooResult")
    too_args: Optional[str] = Field(None, alias="tooArgs")

    class Config:
        populate_by_name = True


class Message(BaseModel):
    role: str
    content: Optional[List[MessageContent]] = None


class ChatInput(BaseModel):
    messages: List[Message] = []
    organization_name: str = Field(..., alias="organizationName")
    name: str
    app_id: Optional[str] = Field(None, alias="appId")
    deep_research: bool = Field(False, alias="deepResearch")

    class Config:
        populate_by_name = True
