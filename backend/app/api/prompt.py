"""
Prompt generation API endpoints
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.prompt import PromptRequest, PromptResponse
from app.services.context_processor import ContextProcessor
from app.services.graph_engine import GraphEngine
from app.services.prompt_generator import PromptGenerator
from app.services.evaluator import EvaluatorService
from app.db.postgres_client import PostgresClient
import uuid
import time

router = APIRouter()

# Initialize services
context_processor = ContextProcessor()
graph_engine = GraphEngine()
prompt_generator = PromptGenerator(graph_engine)
evaluator = EvaluatorService()
postgres = PostgresClient()

@router.post("/generate", response_model=PromptResponse)
async def generate_prompt(request: PromptRequest):
    """Generate enhanced prompts from user input"""
    start_time = time.time()
    
    try:
        # Step 1: Process context
        parsed_context = context_processor.process_input(
            request.user_input,
            request.files
        )
        
        # Step 2: Build graph
        constraints_dict = request.constraints.dict() if request.constraints else {}
        graph = graph_engine.build_graph(parsed_context, constraints_dict)
        
        # Step 3: Generate prompts
        constraints = request.constraints or request.constraints.__class__()
        response = prompt_generator.generate_prompt(
            graph,
            request.user_input,
            constraints
        )
        
        # Step 4: Store session
        session_id = str(uuid.uuid4())
        processing_time = int((time.time() - start_time) * 1000)
        response.metadata.processing_time_ms = processing_time
        
        # Store session (graph_structure is already a dict from graph.dict())
        postgres.create_session(
            session_id,
            request.user_input,
            generated_prompts={
                "system": response.system_prompt,
                "developer": response.developer_prompt,
                "user": response.user_prompt,
                "evaluation": response.evaluation_prompt
            },
            graph_structure=response.graph_structure,
            metadata=response.metadata.dict()
        )
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating prompt: {str(e)}")

@router.post("/evaluate")
async def evaluate_prompt_response(
    response_text: str,
    session_id: str
):
    """Evaluate a prompt response"""
    try:
        # Retrieve session
        session = postgres.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Reconstruct graph from stored structure
        from app.models.graph import GraphStructure, GraphNode, GraphEdge, NodeType, EdgeType
        graph_data = session.get("graph_structure", {})
        
        if graph_data:
            nodes = [GraphNode(**n) for n in graph_data.get("nodes", [])]
            edges = [GraphEdge(**e) for e in graph_data.get("edges", [])]
            graph = GraphStructure(nodes=nodes, edges=edges, metadata=graph_data.get("metadata", {}))
        else:
            graph = None
        
        if not graph:
            raise HTTPException(status_code=400, detail="Graph structure not found in session")
        
        # Evaluate
        expected_format = session.get("metadata", {}).get("output_format")
        evaluation = evaluator.evaluate_response(
            response_text,
            graph,
            expected_format
        )
        
        # Update graph weights
        success = evaluation["overall_score"] > 0.7
        evaluator.update_graph_weights(graph, evaluation, success)
        
        return {
            "evaluation": evaluation,
            "success": success,
            "recommendations": _get_recommendations(evaluation)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error evaluating response: {str(e)}")

@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Retrieve a prompt session"""
    session = postgres.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

def _get_recommendations(evaluation: dict) -> list:
    """Generate recommendations based on evaluation"""
    recommendations = []
    
    if evaluation["relevance"] < 0.7:
        recommendations.append("Response may not be fully relevant to the task. Consider refining the prompt.")
    
    if evaluation["completeness"] < 0.7:
        recommendations.append("Response may be incomplete. Add more specific requirements.")
    
    if evaluation["hallucination_score"] > 0.3:
        recommendations.append("Potential hallucinations detected. Verify facts and add more context.")
    
    if evaluation["format_compliance"] < 0.8:
        recommendations.append("Output format may not match requirements. Clarify format constraints.")
    
    return recommendations

