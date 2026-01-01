"""
Graph-related Pydantic models
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class NodeType(str, Enum):
    CONCEPT = "Concept"
    TASK = "Task"
    ENTITY = "Entity"
    CONSTRAINT = "Constraint"
    DOMAIN_KNOWLEDGE = "DomainKnowledge"
    EXAMPLE = "Example"
    OUTPUT_REQUIREMENT = "OutputRequirement"
    EVALUATION_CRITERIA = "EvaluationCriteria"

class EdgeType(str, Enum):
    SEMANTICALLY_RELATED = "SEMANTICALLY_RELATED"
    SUBCONCEPT_OF = "SUBCONCEPT_OF"
    INSTANCE_OF = "INSTANCE_OF"
    DEPENDS_ON = "DEPENDS_ON"
    REQUIRES = "REQUIRES"
    CONSTRAINED_BY = "CONSTRAINED_BY"
    ENFORCES = "ENFORCES"
    LIMITS = "LIMITS"
    SUPPORTS = "SUPPORTS"
    ILLUSTRATES = "ILLUSTRATES"
    DEMONSTRATES = "DEMONSTRATES"

class GraphNode(BaseModel):
    id: str
    type: NodeType
    name: str
    description: Optional[str] = None
    confidence: float = Field(0.5, ge=0.0, le=1.0)
    source: str = Field(..., description="Origin: user_input, extracted, inferred, enriched")
    properties: Dict[str, Any] = Field(default_factory=dict)
    embeddings: Optional[List[float]] = None

class GraphEdge(BaseModel):
    id: str
    source_id: str
    target_id: str
    type: EdgeType
    weight: float = Field(1.0, ge=0.0, le=1.0)
    confidence: float = Field(0.5, ge=0.0, le=1.0)
    properties: Dict[str, Any] = Field(default_factory=dict)

class GraphStructure(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    metadata: Dict[str, Any] = Field(default_factory=dict)

