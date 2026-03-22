import logging
from fastapi import APIRouter, HTTPException
from app.models.schemas import ResearchRequest, ResearchResponse
from app.agents.pipeline import run_pipeline

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest) -> ResearchResponse:
    try:
        return run_pipeline(request.query)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Pipeline error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Pipeline execution failed")

@router.get("/agents")
async def list_agents():
    return {"agents": [
        {"id": "orchestrator", "role": "Task decomposition",   "pattern": "Planner"},
        {"id": "researcher",   "role": "Information gathering","pattern": "Tool-use"},
        {"id": "analyst",      "role": "Insight extraction",   "pattern": "ReAct"},
        {"id": "critic",       "role": "Quality auditing",     "pattern": "Self-reflection"},
        {"id": "writer",       "role": "Report synthesis",     "pattern": "Summariser"},
    ]}
