"""
Graph Engine: Semantic graph construction and reasoning
"""
from typing import List, Dict, Any, Optional
from app.models.graph import GraphNode, GraphEdge, NodeType, EdgeType, GraphStructure
from app.models.context import ParsedContext
from app.db.neo4j_client import Neo4jClient
from app.db.qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from app.core.config import settings
import logging
import uuid
import numpy as np

logger = logging.getLogger(__name__)

class GraphEngine:
    def __init__(self):
        self.neo4j = Neo4jClient()
        self.qdrant = QdrantClient()
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    
    def build_graph(self, parsed_context: ParsedContext, constraints: Optional[Dict[str, Any]] = None) -> GraphStructure:
        """Build semantic graph from parsed context"""
        nodes = []
        edges = []
        node_map = {}  # Map concept names to node IDs
        
        # Step 1: Create concept nodes from extracted concepts
        for concept in parsed_context.concepts:
            node_id = str(uuid.uuid4())
            embedding = self.embedding_model.encode(concept).tolist()
            
            node = GraphNode(
                id=node_id,
                type=NodeType.CONCEPT,
                name=concept,
                description=f"Concept: {concept}",
                confidence=0.7,
                source="extracted",
                properties={"original_text": concept},
                embeddings=embedding
            )
            nodes.append(node)
            node_map[concept] = node_id
            
            # Store in Neo4j
            self.neo4j.create_node(
                "Concept",
                {
                    "id": node_id,
                    "name": concept,
                    "description": node.description,
                    "confidence": node.confidence,
                    "source": node.source
                }
            )
            
            # Store embedding in Qdrant
            self.qdrant.upsert_embedding(
                node_id,
                embedding,
                {"type": "concept", "name": concept, "source": "extracted"}
            )
        
        # Step 2: Create entity nodes
        for entity in parsed_context.entities:
            node_id = str(uuid.uuid4())
            embedding = self.embedding_model.encode(entity["text"]).tolist()
            
            node = GraphNode(
                id=node_id,
                type=NodeType.ENTITY,
                name=entity["text"],
                description=f"Entity: {entity['text']} ({entity['label']})",
                confidence=entity.get("confidence", 0.8),
                source="extracted",
                properties={
                    "label": entity["label"],
                    "start": entity["start"],
                    "end": entity["end"]
                },
                embeddings=embedding
            )
            nodes.append(node)
            
            # Link entity to concept if similar
            for concept, concept_id in node_map.items():
                similarity = self._calculate_similarity(concept, entity["text"])
                if similarity > 0.7:
                    edge = GraphEdge(
                        id=str(uuid.uuid4()),
                        source_id=concept_id,
                        target_id=node_id,
                        type=EdgeType.INSTANCE_OF,
                        weight=similarity,
                        confidence=0.8
                    )
                    edges.append(edge)
        
        # Step 3: Create task nodes from text analysis
        tasks = self._extract_tasks(parsed_context.text_content)
        for task in tasks:
            node_id = str(uuid.uuid4())
            embedding = self.embedding_model.encode(task["description"]).tolist()
            
            node = GraphNode(
                id=node_id,
                type=NodeType.TASK,
                name=task["name"],
                description=task["description"],
                confidence=task.get("confidence", 0.75),
                source="inferred",
                properties={
                    "priority": task.get("priority", "medium"),
                    "dependencies": task.get("dependencies", [])
                },
                embeddings=embedding
            )
            nodes.append(node)
            
            # Link task to related concepts
            for concept, concept_id in node_map.items():
                similarity = self._calculate_similarity(concept, task["description"])
                if similarity > 0.6:
                    edge = GraphEdge(
                        id=str(uuid.uuid4()),
                        source_id=node_id,
                        target_id=concept_id,
                        type=EdgeType.REQUIRES,
                        weight=similarity,
                        confidence=0.7
                    )
                    edges.append(edge)
        
        # Step 4: Create constraint nodes
        if constraints:
            constraint_node_id = str(uuid.uuid4())
            constraint_text = str(constraints)
            embedding = self.embedding_model.encode(constraint_text).tolist()
            
            node = GraphNode(
                id=constraint_node_id,
                type=NodeType.CONSTRAINT,
                name="User Constraints",
                description=constraint_text,
                confidence=0.95,
                source="user_input",
                properties=constraints,
                embeddings=embedding
            )
            nodes.append(node)
        
        # Step 5: Enrich graph with similar knowledge
        enriched_nodes = self._enrich_graph(nodes)
        nodes.extend(enriched_nodes)
        
        # Step 6: Create semantic relationships between concepts
        semantic_edges = self._create_semantic_relationships(nodes)
        edges.extend(semantic_edges)
        
        # Step 7: Prune low-confidence nodes
        nodes, edges = self._prune_graph(nodes, edges, min_confidence=0.5)
        
        return GraphStructure(nodes=nodes, edges=edges, metadata={
            "node_count": len(nodes),
            "edge_count": len(edges),
            "source": "parsed_context"
        })
    
    def _extract_tasks(self, text: str) -> List[Dict[str, Any]]:
        """Extract tasks from text using heuristics"""
        tasks = []
        text_lower = text.lower()
        
        # Look for imperative verbs and action phrases
        action_verbs = ["create", "build", "implement", "design", "develop", "generate", "write", "make"]
        
        sentences = text.split(".")
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            for verb in action_verbs:
                if verb in sentence.lower():
                    tasks.append({
                        "name": f"Task: {sentence[:50]}",
                        "description": sentence,
                        "priority": "high" if any(word in sentence.lower() for word in ["must", "required", "critical"]) else "medium",
                        "confidence": 0.75
                    })
                    break
        
        return tasks
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        emb1 = np.array(self.embedding_model.encode(text1))
        emb2 = np.array(self.embedding_model.encode(text2))
        
        # Cosine similarity
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def _enrich_graph(self, nodes: List[GraphNode]) -> List[GraphNode]:
        """Enrich graph with similar knowledge from vector store"""
        enriched_nodes = []
        
        for node in nodes:
            if node.embeddings:
                # Search for similar concepts
                similar = self.qdrant.search_similar(
                    node.embeddings,
                    limit=3,
                    score_threshold=0.75
                )
                
                for result in similar:
                    # Create enriched knowledge node
                    enriched_node = GraphNode(
                        id=result["id"],
                        type=NodeType.DOMAIN_KNOWLEDGE,
                        name=result["payload"].get("name", "Knowledge"),
                        description=result["payload"].get("content", ""),
                        confidence=result["score"],
                        source="enriched",
                        properties=result["payload"]
                    )
                    enriched_nodes.append(enriched_node)
        
        return enriched_nodes
    
    def _create_semantic_relationships(self, nodes: List[GraphNode]) -> List[GraphEdge]:
        """Create semantic relationships between nodes"""
        edges = []
        
        concept_nodes = [n for n in nodes if n.type == NodeType.CONCEPT]
        
        for i, node1 in enumerate(concept_nodes):
            for node2 in concept_nodes[i+1:]:
                if node1.embeddings and node2.embeddings:
                    similarity = self._calculate_similarity(
                        node1.name,
                        node2.name
                    )
                    
                    if similarity > 0.7:
                        edge = GraphEdge(
                            id=str(uuid.uuid4()),
                            source_id=node1.id,
                            target_id=node2.id,
                            type=EdgeType.SEMANTICALLY_RELATED,
                            weight=similarity,
                            confidence=0.8
                        )
                        edges.append(edge)
        
        return edges
    
    def _prune_graph(self, nodes: List[GraphNode], edges: List[GraphEdge], min_confidence: float = 0.5) -> tuple:
        """Remove low-confidence nodes and their edges"""
        # Filter nodes
        pruned_nodes = [n for n in nodes if n.confidence >= min_confidence]
        node_ids = {n.id for n in pruned_nodes}
        
        # Filter edges (only keep edges between remaining nodes)
        pruned_edges = [
            e for e in edges
            if e.source_id in node_ids and e.target_id in node_ids
        ]
        
        return pruned_nodes, pruned_edges
    
    def calculate_context_health(self, graph: GraphStructure) -> float:
        """Calculate context health score (0.0-1.0)"""
        if not graph.nodes:
            return 0.0
        
        # Factors:
        # 1. Average confidence of nodes
        avg_confidence = sum(n.confidence for n in graph.nodes) / len(graph.nodes)
        
        # 2. Graph connectivity (more edges = better)
        connectivity = min(len(graph.edges) / max(len(graph.nodes) * 2, 1), 1.0)
        
        # 3. Diversity of node types
        node_types = set(n.type for n in graph.nodes)
        diversity = len(node_types) / 8.0  # 8 possible node types
        
        # Weighted average
        health = (avg_confidence * 0.5) + (connectivity * 0.3) + (diversity * 0.2)
        return min(health, 1.0)
    
    def update_node_weights(self, node_id: str, success: bool, weight_delta: float = 0.1):
        """Update node weights based on prompt success"""
        # Find node in Neo4j and update confidence
        node = self.neo4j.get_node(node_id)
        if node:
            current_confidence = node.get("n", {}).get("confidence", 0.5)
            new_confidence = min(1.0, max(0.0, current_confidence + (weight_delta if success else -weight_delta)))
            self.neo4j.update_node_confidence(node_id, new_confidence)

