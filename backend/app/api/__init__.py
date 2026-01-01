"""
API routes
"""
from fastapi import APIRouter
from app.api import prompt, graph, health

router = APIRouter()

router.include_router(prompt.router, prefix="/prompt", tags=["prompt"])
router.include_router(graph.router, prefix="/graph", tags=["graph"])
router.include_router(health.router, prefix="/health", tags=["health"])

