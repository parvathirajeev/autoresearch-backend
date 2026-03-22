import logging, time
from app.agents.agents import run_orchestrator, run_researcher, run_analyst, run_critic, run_writer
from app.models.schemas import ResearchResponse, PipelineTrace

logger = logging.getLogger(__name__)

def run_pipeline(query: str) -> ResearchResponse:
    start = time.perf_counter()
    logger.info(f"Pipeline started: '{query}'")

    orch = run_orchestrator(query)
    res  = run_researcher(query, orch.subtopics)
    anal = run_analyst(query, res.findings)
    crit = run_critic(query, anal.insights, anal.key_tension)
    report = run_writer(query, res.findings, anal.insights, anal.key_tension, crit.gaps, crit.confidence)

    ms = round((time.perf_counter() - start) * 1000, 2)
    logger.info(f"Pipeline complete | {ms}ms")

    return ResearchResponse(
        query=query,
        report=report,
        confidence=crit.confidence,
        trace=PipelineTrace(orchestrator=orch, researcher=res, analyst=anal, critic=crit),
    )
