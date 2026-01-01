# Graph-Based Context-Aware Prompt Enhancer

A production-ready application that uses semantic graph reasoning to generate high-quality, structured, intent-aligned prompts for LLMs.

## Overview

This system is NOT a simple prompt rewriter. It deeply understands user context using graph reasoning and generates high-quality prompts through intelligent analysis, not keyword expansion.

## Features

- **Multi-Format Input**: Supports raw text, PDF, DOCX, TXT, Markdown, JSON, CSV, and URLs
- **Semantic Graph Construction**: Automatically builds knowledge graphs from context
- **Graph Enrichment**: Enhances graphs with embeddings and domain knowledge
- **Adaptive Prompt Generation**: Generates system, developer, and user prompts
- **Reasoning Strategy Selection**: Automatically selects CoT, ToT, ReAct, or Plan-and-Execute
- **LLM-Specific Optimization**: Tailored prompts for GPT, Claude, Gemini, and open-source models
- **Evaluation & Feedback**: Quality assessment with RAGAS metrics and learning loops
- **Interactive Graph Visualization**: Real-time graph exploration
- **Context Health Monitoring**: Track completeness and relevance scores

## Architecture

```
Frontend (React) → API Gateway (FastAPI) → Services
                                      ↓
                    Context Processor → Graph Engine → Prompt Generator
                                      ↓
                    Neo4j (Graph) + Qdrant (Vector) + PostgreSQL (Metadata)
```

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Docker (for databases)

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env
# Edit .env with your configuration

# Start services (Docker)
docker-compose up -d

# Run backend
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
prompt-enhancer/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── core/         # Configuration
│   │   ├── db/           # Database clients
│   │   ├── models/       # Pydantic models
│   │   └── services/     # Business logic
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── pages/       # Page components
│   │   ├── services/    # API clients
│   │   └── utils/       # Utilities
│   └── package.json
└── docs/                # Documentation
```

## API Documentation

Once the backend is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Usage Example

1. Enter your prompt in the frontend
2. Set constraints (target LLM, format, tone, etc.)
3. System builds semantic graph from your input
4. Graph is enriched with domain knowledge
5. Enhanced prompts are generated
6. View graph visualization and context health
7. Export to ChatGPT/Claude or copy prompts

## Roadmap

- [x] Backend foundation (Week 1-2)
- [x] Graph engine core (Week 1-2)
- [x] Graph enrichment (Week 3-4)
- [x] Prompt generation (Week 3-4)
- [x] Frontend development (Week 5-6)
- [x] Evaluation & feedback (Week 5-6)
- [ ] Production deployment
- [ ] Multi-agent system
- [ ] Auto-debug mode
- [ ] Self-healing prompts

## License

MIT

