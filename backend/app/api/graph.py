"""
Graph visualization and manipulation API endpoints
"""
from fastapi import APIRouter, HTTPException
from app.db.neo4j_client import Neo4jClient
from app.models.graph import GraphStructure
from typing import Optional, List

router = APIRouter()
neo4j = Neo4jClient()

@router.get("/structure")
async def get_graph_structure(node_ids: Optional[List[str]] = None):
    """Get graph structure for visualization"""
    try:
        structure = neo4j.get_graph_structure(node_ids)
        return structure
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving graph: {str(e)}")

@router.get("/node/{node_id}")
async def get_node(node_id: str):
    """Get a specific node"""
    node = neo4j.get_node(node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    return node

@router.get("/nodes/{node_type}")
async def get_nodes_by_type(node_type: str, limit: int = 100):
    """Get nodes by type"""
    nodes = neo4j.find_nodes_by_type(node_type, limit)
    return {"nodes": nodes, "count": len(nodes)}

@router.put("/node/{node_id}/confidence")
async def update_node_confidence(node_id: str, confidence: float):
    """Update node confidence score"""
    if not 0.0 <= confidence <= 1.0:
        raise HTTPException(status_code=400, detail="Confidence must be between 0.0 and 1.0")
    
    success = neo4j.update_node_confidence(node_id, confidence)
    if not success:
        raise HTTPException(status_code=404, detail="Node not found")
    
    return {"success": True, "node_id": node_id, "confidence": confidence}

