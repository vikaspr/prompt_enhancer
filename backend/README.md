# Graph-Based Prompt Enhancer - Backend

Production-ready backend for the Graph-Based Context-Aware Prompt Enhancer system.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start required services:
- Neo4j: `docker run -p 7687:7687 -p 7474:7474 neo4j:latest`
- Qdrant: `docker run -p 6333:6333 qdrant/qdrant`
- PostgreSQL: `docker run -p 5432:5432 postgres:latest`
- Redis: `docker run -p 6379:6379 redis:latest`

4. Run the application:
```bash
uvicorn app.main:app --reload --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Architecture

- `app/api/`: FastAPI routes
- `app/core/`: Core configuration
- `app/db/`: Database clients (Neo4j, Qdrant, PostgreSQL, Redis)
- `app/models/`: Pydantic models
- `app/services/`: Business logic (Context Processor, Graph Engine, Prompt Generator, Evaluator)

