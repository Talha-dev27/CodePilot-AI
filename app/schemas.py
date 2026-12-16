from typing import Literal, Optional
from pydantic import BaseModel, Field


class RepositorySummary(BaseModel):
    id: int
    name: str
    full_name: str
    private: bool
    default_branch: str
    description: Optional[str] = None
    html_url: str


class FileReadRequest(BaseModel):
    owner: str = Field(min_length=1, max_length=100)
    repo: str = Field(min_length=1, max_length=100)
    path: str = Field(min_length=1, max_length=1024)
    ref: Optional[str] = Field(default=None, max_length=255)


class FileReadResponse(BaseModel):
    path: str
    content: str
    sha: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=30)
    language: Literal["python", "javascript", "typescript"] = "python"
    max_tokens: int = Field(default=1024, ge=128, le=4096)
    repository_context: Optional[str] = Field(default=None, max_length=30000)


class ChatResponse(BaseModel):
    message: str
    model: str
    provider: str

