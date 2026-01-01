"""
Prompt Generator: LLM-adaptive prompt synthesis
"""
from typing import Dict, Any, Optional
from app.models.graph import GraphStructure
from app.models.prompt import (
    PromptResponse,
    PromptMetadata,
    ReasoningStrategy,
    TargetLLM,
    Constraints,
    OutputFormat,
    Tone
)
from app.services.graph_engine import GraphEngine
import logging

logger = logging.getLogger(__name__)

class PromptGenerator:
    def __init__(self, graph_engine: GraphEngine):
        self.graph_engine = graph_engine
    
    def generate_prompt(
        self,
        graph: GraphStructure,
        user_input: str,
        constraints: Constraints
    ) -> PromptResponse:
        """Generate system, developer, and user prompts from graph"""
        
        # Step 1: Analyze graph and select reasoning strategy
        reasoning_strategy = self._select_reasoning_strategy(graph, constraints.target_llm)
        
        # Step 2: Extract core concepts
        core_concepts = self._extract_core_concepts(graph, min_confidence=0.7)
        
        # Step 3: Build task hierarchy
        task_hierarchy = self._build_task_hierarchy(graph)
        
        # Step 4: Generate prompts
        system_prompt = self._build_system_prompt(
            core_concepts,
            constraints,
            reasoning_strategy
        )
        
        developer_prompt = self._build_developer_prompt(
            task_hierarchy,
            graph,
            constraints
        )
        
        user_prompt = self._build_user_prompt(
            user_input,
            core_concepts,
            graph
        )
        
        evaluation_prompt = None
        if constraints.include_evaluation:
            evaluation_prompt = self._build_evaluation_prompt(
                graph,
                constraints
            )
        
        # Calculate metadata
        confidence = self._calculate_overall_confidence(graph)
        context_health = self.graph_engine.calculate_context_health(graph)
        
        metadata = PromptMetadata(
            reasoning_strategy=reasoning_strategy,
            confidence=confidence,
            context_health=context_health,
            graph_node_count=len(graph.nodes),
            graph_edge_count=len(graph.edges)
        )
        
        return PromptResponse(
            system_prompt=system_prompt,
            developer_prompt=developer_prompt,
            user_prompt=user_prompt,
            evaluation_prompt=evaluation_prompt,
            metadata=metadata,
            graph_structure={
                "nodes": [n.dict() for n in graph.nodes],
                "edges": [e.dict() for e in graph.edges],
                "metadata": graph.metadata
            }
        )
    
    def _select_reasoning_strategy(
        self,
        graph: GraphStructure,
        target_llm: Optional[TargetLLM]
    ) -> ReasoningStrategy:
        """Select appropriate reasoning strategy based on graph complexity"""
        complexity = self._calculate_graph_complexity(graph)
        task_count = len([n for n in graph.nodes if n.type.value == "Task"])
        dependency_depth = self._calculate_max_dependency_depth(graph)
        
        if complexity > 0.7 and task_count > 5:
            return ReasoningStrategy.PLAN_AND_EXECUTE
        elif dependency_depth > 3:
            return ReasoningStrategy.TREE_OF_THOUGHTS
        elif self._has_feedback_loop(graph):
            return ReasoningStrategy.REACT
        elif target_llm in [TargetLLM.CLAUDE_3, TargetLLM.CLAUDE_2]:
            return ReasoningStrategy.CHAIN_OF_THOUGHT
        else:
            return ReasoningStrategy.DIRECT
    
    def _calculate_graph_complexity(self, graph: GraphStructure) -> float:
        """Calculate graph complexity (0.0-1.0)"""
        node_count = len(graph.nodes)
        edge_count = len(graph.edges)
        
        # Normalize to 0-1 scale (assuming max 100 nodes, 200 edges)
        complexity = min(1.0, (node_count / 100.0) * 0.5 + (edge_count / 200.0) * 0.5)
        return complexity
    
    def _calculate_max_dependency_depth(self, graph: GraphStructure) -> int:
        """Calculate maximum dependency depth in task graph"""
        task_nodes = {n.id: n for n in graph.nodes if n.type.value == "Task"}
        task_edges = [
            e for e in graph.edges
            if e.type.value == "DEPENDS_ON" and e.source_id in task_nodes
        ]
        
        if not task_nodes:
            return 0
        
        # Build adjacency list
        adj = {node_id: [] for node_id in task_nodes}
        for edge in task_edges:
            adj[edge.source_id].append(edge.target_id)
        
        # DFS to find max depth
        max_depth = 0
        visited = set()
        
        def dfs(node_id: str, depth: int):
            nonlocal max_depth
            if node_id in visited:
                return
            visited.add(node_id)
            max_depth = max(max_depth, depth)
            
            for neighbor in adj.get(node_id, []):
                dfs(neighbor, depth + 1)
        
        for node_id in task_nodes:
            if node_id not in visited:
                dfs(node_id, 0)
        
        return max_depth
    
    def _has_feedback_loop(self, graph: GraphStructure) -> bool:
        """Check if graph has feedback loops (for ReAct)"""
        # Simple check: if there are bidirectional edges or cycles
        edge_pairs = {(e.source_id, e.target_id) for e in graph.edges}
        reverse_pairs = {(e.target_id, e.source_id) for e in graph.edges}
        
        return len(edge_pairs & reverse_pairs) > 0
    
    def _extract_core_concepts(self, graph: GraphStructure, min_confidence: float) -> list:
        """Extract core concepts from graph"""
        concepts = [
            n for n in graph.nodes
            if n.type.value == "Concept" and n.confidence >= min_confidence
        ]
        return sorted(concepts, key=lambda x: x.confidence, reverse=True)
    
    def _build_task_hierarchy(self, graph: GraphStructure) -> list:
        """Build hierarchical task structure"""
        tasks = [n for n in graph.nodes if n.type.value == "Task"]
        task_edges = [
            e for e in graph.edges
            if e.type.value == "DEPENDS_ON" and e.source_id in {t.id for t in tasks}
        ]
        
        # Build hierarchy
        hierarchy = []
        for task in tasks:
            dependencies = [
                e.target_id for e in task_edges
                if e.source_id == task.id
            ]
            hierarchy.append({
                "task": task,
                "dependencies": dependencies
            })
        
        return hierarchy
    
    def _build_system_prompt(
        self,
        core_concepts: list,
        constraints: Constraints,
        reasoning_strategy: ReasoningStrategy
    ) -> str:
        """Build system prompt"""
        # Infer role from concepts
        role = self._infer_role(core_concepts)
        
        # Build constraints text
        constraints_text = []
        if constraints.output_format:
            constraints_text.append(f"- Output format: {constraints.output_format.value}")
        if constraints.token_limit:
            constraints_text.append(f"- Maximum token budget: {constraints.token_limit}")
        if constraints.tone:
            constraints_text.append(f"- Tone: {constraints.tone.value}")
        
        # Build capabilities
        capabilities = self._infer_capabilities(core_concepts)
        
        prompt = f"""You are {role}.

{capabilities}

Constraints:
{chr(10).join(constraints_text) if constraints_text else "- None specified"}

Reasoning Strategy: {reasoning_strategy.value}
"""
        return prompt.strip()
    
    def _build_developer_prompt(
        self,
        task_hierarchy: list,
        graph: GraphStructure,
        constraints: Constraints
    ) -> str:
        """Build developer prompt with implementation details"""
        prompt_parts = []
        
        # Add task breakdown
        if task_hierarchy:
            prompt_parts.append("Implement the following components:\n")
            for i, item in enumerate(task_hierarchy, 1):
                task = item["task"]
                prompt_parts.append(f"{i}. {task.name}")
                prompt_parts.append(f"   {task.description}")
                if item["dependencies"]:
                    prompt_parts.append(f"   Dependencies: {len(item['dependencies'])} tasks")
                prompt_parts.append("")
        
        # Add examples from graph
        examples = [n for n in graph.nodes if n.type.value == "Example"]
        if examples:
            prompt_parts.append("Reference Examples:")
            for example in examples[:3]:  # Limit to 3 examples
                prompt_parts.append(f"- {example.name}: {example.description[:200]}")
            prompt_parts.append("")
        
        # Add output format requirements
        if constraints.output_format:
            prompt_parts.append(f"Output Format: {self._format_output_requirements(constraints.output_format)}")
        
        return "\n".join(prompt_parts).strip()
    
    def _build_user_prompt(
        self,
        user_input: str,
        core_concepts: list,
        graph: GraphStructure
    ) -> str:
        """Build user prompt"""
        # Start with original input
        prompt = user_input
        
        # Add context summary if available
        if core_concepts:
            concept_names = [c.name for c in core_concepts[:5]]
            prompt += f"\n\nContext: {', '.join(concept_names)}"
        
        # Add clarifications for ambiguities
        ambiguities = self._identify_ambiguities(graph)
        if ambiguities:
            prompt += f"\n\nClarifications: {', '.join(ambiguities)}"
        
        return prompt.strip()
    
    def _build_evaluation_prompt(
        self,
        graph: GraphStructure,
        constraints: Constraints
    ) -> str:
        """Build evaluation prompt for self-checking"""
        criteria_nodes = [n for n in graph.nodes if n.type.value == "EvaluationCriteria"]
        
        prompt = "Evaluate the response against the following criteria:\n"
        
        if criteria_nodes:
            for criterion in criteria_nodes:
                prompt += f"- {criterion.name}: {criterion.description}\n"
        else:
            prompt += "- Relevance to the task\n"
            prompt += "- Completeness of the response\n"
            prompt += "- Correctness of information\n"
        
        if constraints.output_format:
            prompt += f"\nVerify output format matches: {constraints.output_format.value}"
        
        return prompt.strip()
    
    def _infer_role(self, core_concepts: list) -> str:
        """Infer role from core concepts"""
        if not core_concepts:
            return "an expert assistant"
        
        concept_text = " ".join([c.name.lower() for c in core_concepts[:5]])
        
        if any(word in concept_text for word in ["api", "rest", "endpoint", "server"]):
            return "an expert API architect"
        elif any(word in concept_text for word in ["code", "function", "class", "module"]):
            return "an expert software engineer"
        elif any(word in concept_text for word in ["data", "database", "query", "model"]):
            return "an expert data engineer"
        elif any(word in concept_text for word in ["design", "ui", "interface", "user"]):
            return "an expert UX/UI designer"
        else:
            return "an expert assistant specializing in the relevant domain"
    
    def _infer_capabilities(self, core_concepts: list) -> str:
        """Infer capabilities from concepts"""
        if not core_concepts:
            return "You have expertise in various domains and can provide high-quality assistance."
        
        capabilities = [
            f"Expert knowledge in {c.name}" for c in core_concepts[:3]
        ]
        return "Your capabilities include:\n" + "\n".join(f"- {cap}" for cap in capabilities)
    
    def _format_output_requirements(self, output_format: OutputFormat) -> str:
        """Format output requirements based on format type"""
        formats = {
            OutputFormat.JSON: "Valid JSON schema with proper structure",
            OutputFormat.CODE: "Well-formatted, production-ready code with comments",
            OutputFormat.EXPLANATION: "Clear, detailed explanation with examples",
            OutputFormat.MARKDOWN: "Properly formatted Markdown with headers and structure",
            OutputFormat.TEXT: "Clear, structured text output"
        }
        return formats.get(output_format, "Structured output")
    
    def _identify_ambiguities(self, graph: GraphStructure) -> list:
        """Identify ambiguities in the graph"""
        ambiguities = []
        
        # Check for low-confidence nodes
        low_confidence = [n for n in graph.nodes if n.confidence < 0.6]
        if low_confidence:
            ambiguities.append("Some concepts have low confidence and may need clarification")
        
        # Check for isolated nodes
        node_ids = {n.id for n in graph.nodes}
        connected_nodes = set()
        for edge in graph.edges:
            connected_nodes.add(edge.source_id)
            connected_nodes.add(edge.target_id)
        
        isolated = node_ids - connected_nodes
        if len(isolated) > len(node_ids) * 0.3:
            ambiguities.append("Many concepts are not well-connected")
        
        return ambiguities
    
    def _calculate_overall_confidence(self, graph: GraphStructure) -> float:
        """Calculate overall confidence of the graph"""
        if not graph.nodes:
            return 0.0
        
        node_confidence = sum(n.confidence for n in graph.nodes) / len(graph.nodes)
        edge_confidence = sum(e.confidence for e in graph.edges) / len(graph.edges) if graph.edges else 0.5
        
        return (node_confidence * 0.7) + (edge_confidence * 0.3)

