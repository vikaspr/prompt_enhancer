"""
Evaluator Service: Quality assessment and feedback loop
"""
from typing import Dict, Any, Optional
from app.models.graph import GraphStructure
from app.db.neo4j_client import Neo4jClient
import logging

logger = logging.getLogger(__name__)

class EvaluatorService:
    def __init__(self):
        self.neo4j = Neo4jClient()
    
    def evaluate_response(
        self,
        response: str,
        graph: GraphStructure,
        expected_output_format: Optional[str] = None
    ) -> Dict[str, Any]:
        """Evaluate LLM response quality"""
        metrics = {
            "relevance": self._evaluate_relevance(response, graph),
            "completeness": self._evaluate_completeness(response, graph),
            "correctness": self._evaluate_correctness(response, graph),
            "hallucination_score": self._detect_hallucinations(response, graph),
            "format_compliance": self._evaluate_format_compliance(response, expected_output_format)
        }
        
        # Calculate overall score
        metrics["overall_score"] = (
            metrics["relevance"] * 0.3 +
            metrics["completeness"] * 0.3 +
            metrics["correctness"] * 0.2 +
            (1.0 - metrics["hallucination_score"]) * 0.15 +
            metrics["format_compliance"] * 0.05
        )
        
        return metrics
    
    def _evaluate_relevance(self, response: str, graph: GraphStructure) -> float:
        """Evaluate relevance to graph concepts"""
        if not graph.nodes:
            return 0.5
        
        # Extract key concepts from graph
        graph_concepts = [n.name.lower() for n in graph.nodes if n.type.value == "Concept"]
        response_lower = response.lower()
        
        # Count how many concepts appear in response
        matches = sum(1 for concept in graph_concepts if concept in response_lower)
        relevance = matches / len(graph_concepts) if graph_concepts else 0.5
        
        return min(relevance, 1.0)
    
    def _evaluate_completeness(self, response: str, graph: GraphStructure) -> float:
        """Evaluate if response addresses all tasks"""
        tasks = [n for n in graph.nodes if n.type.value == "Task"]
        if not tasks:
            return 0.5
        
        response_lower = response.lower()
        task_mentions = sum(
            1 for task in tasks
            if any(word in response_lower for word in task.name.lower().split())
        )
        
        completeness = task_mentions / len(tasks) if tasks else 0.5
        return min(completeness, 1.0)
    
    def _evaluate_correctness(self, response: str, graph: GraphStructure) -> float:
        """Evaluate correctness (basic heuristic)"""
        # Check for common error patterns
        error_indicators = [
            "error:",
            "undefined",
            "null pointer",
            "syntax error",
            "not found"
        ]
        
        response_lower = response.lower()
        errors = sum(1 for indicator in error_indicators if indicator in response_lower)
        
        # Penalize for errors
        correctness = max(0.0, 1.0 - (errors * 0.2))
        return correctness
    
    def _detect_hallucinations(self, response: str, graph: GraphStructure) -> float:
        """Detect potential hallucinations (0.0 = no hallucinations, 1.0 = many)"""
        # Simple heuristic: check if response contains concepts not in graph
        graph_concepts = set(n.name.lower() for n in graph.nodes)
        response_words = set(response.lower().split())
        
        # Filter out common words
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        response_words = response_words - common_words
        
        # Count words not in graph
        unknown_words = response_words - graph_concepts
        hallucination_score = len(unknown_words) / max(len(response_words), 1)
        
        # Normalize to 0-1 (higher = more hallucinations)
        return min(hallucination_score, 1.0)
    
    def _evaluate_format_compliance(
        self,
        response: str,
        expected_format: Optional[str]
    ) -> float:
        """Evaluate if response matches expected format"""
        if not expected_format:
            return 1.0
        
        response_lower = response.lower()
        format_lower = expected_format.lower()
        
        # Basic format checks
        if format_lower == "json":
            try:
                import json
                json.loads(response)
                return 1.0
            except:
                return 0.0
        elif format_lower == "code":
            # Check for code-like patterns
            code_indicators = ["def ", "function", "class ", "import ", "return "]
            return 1.0 if any(indicator in response_lower for indicator in code_indicators) else 0.5
        elif format_lower == "markdown":
            markdown_indicators = ["#", "##", "*", "```"]
            return 1.0 if any(indicator in response for indicator in markdown_indicators) else 0.5
        else:
            return 0.5
    
    def update_graph_weights(
        self,
        graph: GraphStructure,
        evaluation_results: Dict[str, Any],
        success: bool
    ):
        """Update graph node weights based on evaluation results"""
        weight_delta = 0.1 if success else -0.1
        
        # Update nodes that were likely used
        for node in graph.nodes:
            if node.confidence > 0.7:  # High confidence nodes
                self.neo4j.update_node_confidence(
                    node.id,
                    min(1.0, max(0.0, node.confidence + weight_delta))
                )

