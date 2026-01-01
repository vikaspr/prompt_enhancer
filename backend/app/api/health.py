"""
Health check endpoints
"""
from fastapi import APIRouter, HTTPException
from app.db.neo4j_client import Neo4jClient
from app.db.qdrant_client import QdrantClient
from app.db.postgres_client import PostgresClient
from app.db.redis_client import RedisClient

router = APIRouter()

@router.get("/")
async def health_check():
    """Basic health check"""
    return {"status": "healthy"}

@router.get("/detailed")
async def detailed_health_check():
    """Detailed health check for all services"""
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    # Check Neo4j
    try:
        neo4j = Neo4jClient()
        neo4j.execute_query("RETURN 1 as test")
        neo4j.close()
        health_status["services"]["neo4j"] = "healthy"
    except Exception as e:
        health_status["services"]["neo4j"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Qdrant
    try:
        qdrant = QdrantClient()
        collections = qdrant.client.get_collections()
        health_status["services"]["qdrant"] = "healthy"
    except Exception as e:
        health_status["services"]["qdrant"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check PostgreSQL
    try:
        postgres = PostgresClient()
        health_status["services"]["postgresql"] = "healthy"
    except Exception as e:
        health_status["services"]["postgresql"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Redis
    try:
        redis = RedisClient()
        redis.set("health_check", "ok", ttl=10)
        health_status["services"]["redis"] = "healthy"
    except Exception as e:
        health_status["services"]["redis"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status

