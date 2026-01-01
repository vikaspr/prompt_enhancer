"""
Prompt-related Pydantic models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal
from enum import Enum

class ReasoningStrategy(str, Enum):
    DIRECT = "Direct"
    CHAIN_OF_THOUGHT = "Chain-of-Thought"
    TREE_OF_THOUGHTS = "Tree-of-Thoughts"
    REACT = "ReAct"
    PLAN_AND_EXECUTE = "Plan-and-Execute"

class TargetLLM(str, Enum):
    GPT_4 = "GPT-4"
    GPT_3_5 = "GPT-3.5"
    CLAUDE_3 = "Claude-3"
    CLAUDE_2 = "Claude-2"
    GEMINI = "Gemini"
    OPEN_SOURCE = "Open-source"

class OutputFormat(str, Enum):
    JSON = "JSON"
    CODE = "code"
    EXPLANATION = "explanation"
    MARKDOWN = "markdown"
    TEXT = "text"

class Tone(str, Enum):
    TECHNICAL = "technical"
    CONVERSATIONAL = "conversational"
    CONCISE = "concise"
    VERBOSE = "verbose"
    FORMAL = "formal"

class Constraints(BaseModel):
    target_llm: Optional[TargetLLM] = TargetLLM.GPT_4
    token_limit: Optional[int] = Field(None, ge=100, le=100000)
    tone: Optional[Tone] = Tone.TECHNICAL
    output_format: Optional[OutputFormat] = OutputFormat.TEXT
    include_evaluation: Optional[bool] = False
    custom_constraints: Optional[Dict[str, Any]] = None

class PromptRequest(BaseModel):
    user_input: str = Field(..., description="Raw user prompt or text")
    files: Optional[list[str]] = Field(None, description="List of file paths or URLs")
    constraints: Optional[Constraints] = Constraints()
    context_sources: Optional[list[str]] = Field(None, description="Additional context URLs or text")

class PromptMetadata(BaseModel):
    reasoning_strategy: ReasoningStrategy
    confidence: float = Field(..., ge=0.0, le=1.0)
    context_health: float = Field(..., ge=0.0, le=1.0)
    processing_time_ms: Optional[int] = None
    graph_node_count: Optional[int] = None
    graph_edge_count: Optional[int] = None

class PromptResponse(BaseModel):
    system_prompt: str
    developer_prompt: str
    user_prompt: str
    evaluation_prompt: Optional[str] = None
    metadata: PromptMetadata
    graph_structure: Optional[Dict[str, Any]] = None

