"""
Context processing models
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class ContextSource(str, Enum):
    USER_INPUT = "user_input"
    FILE_UPLOAD = "file_upload"
    URL = "url"
    STRUCTURED_DATA = "structured_data"
    PASTED_CONTENT = "pasted_content"

class FileType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MARKDOWN = "markdown"
    JSON = "json"
    CSV = "csv"

class ContextInput(BaseModel):
    raw_text: str
    source: ContextSource
    file_type: Optional[FileType] = None
    file_path: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ParsedContext(BaseModel):
    text_content: str
    chunks: List[str] = Field(default_factory=list)
    entities: List[Dict[str, Any]] = Field(default_factory=list)
    concepts: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

