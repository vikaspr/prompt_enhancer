"""
Neo4j graph database client
"""
from neo4j import GraphDatabase
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class Neo4jClient:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
    
    def close(self):
        self.driver.close()
    
    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a Cypher query and return results"""
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    
    def create_node(self, node_type: str, properties: Dict[str, Any]) -> str:
        """Create a node and return its ID"""
        query = f"""
        CREATE (n:{node_type} $properties)
        RETURN id(n) as node_id
        """
        result = self.execute_query(query, {"properties": properties})
        return str(result[0]["node_id"]) if result else None
    
    def create_relationship(
        self,
        source_id: str,
        target_id: str,
        rel_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Create a relationship between two nodes"""
        query = f"""
        MATCH (a), (b)
        WHERE id(a) = $source_id AND id(b) = $target_id
        CREATE (a)-[r:{rel_type} $properties]->(b)
        RETURN r
        """
        result = self.execute_query(
            query,
            {
                "source_id": int(source_id),
                "target_id": int(target_id),
                "properties": properties or {}
            }
        )
        return len(result) > 0
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get a node by ID"""
        query = """
        MATCH (n)
        WHERE id(n) = $node_id
        RETURN n, labels(n) as labels
        """
        result = self.execute_query(query, {"node_id": int(node_id)})
        return result[0] if result else None
    
    def find_nodes_by_type(self, node_type: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Find all nodes of a specific type"""
        query = f"""
        MATCH (n:{node_type})
        RETURN n, id(n) as node_id
        LIMIT $limit
        """
        return self.execute_query(query, {"limit": limit})
    
    def get_graph_structure(self, node_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """Get graph structure for visualization"""
        if node_ids:
            query = """
            MATCH (n)-[r]->(m)
            WHERE id(n) IN $node_ids OR id(m) IN $node_ids
            RETURN n, r, m, id(n) as source_id, id(m) as target_id, type(r) as rel_type
            """
            results = self.execute_query(query, {"node_ids": [int(nid) for nid in node_ids]})
        else:
            query = """
            MATCH (n)-[r]->(m)
            RETURN n, r, m, id(n) as source_id, id(m) as target_id, type(r) as rel_type
            LIMIT 1000
            """
            results = self.execute_query(query)
        
        nodes = []
        edges = []
        seen_nodes = set()
        
        for record in results:
            source_id = str(record["source_id"])
            target_id = str(record["target_id"])
            
            if source_id not in seen_nodes:
                nodes.append({
                    "id": source_id,
                    "data": dict(record["n"]),
                    "labels": list(record.get("n", {}).keys())
                })
                seen_nodes.add(source_id)
            
            if target_id not in seen_nodes:
                nodes.append({
                    "id": target_id,
                    "data": dict(record["m"]),
                    "labels": list(record.get("m", {}).keys())
                })
                seen_nodes.add(target_id)
            
            edges.append({
                "id": f"{source_id}-{target_id}",
                "source": source_id,
                "target": target_id,
                "type": record["rel_type"],
                "data": dict(record["r"])
            })
        
        return {"nodes": nodes, "edges": edges}
    
    def update_node_confidence(self, node_id: str, confidence: float) -> bool:
        """Update confidence score of a node"""
        query = """
        MATCH (n)
        WHERE id(n) = $node_id
        SET n.confidence = $confidence, n.updated_at = timestamp()
        RETURN n
        """
        result = self.execute_query(query, {"node_id": int(node_id), "confidence": confidence})
        return len(result) > 0

