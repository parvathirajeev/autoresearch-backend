import logging
from app.agents.llm_client import call_llm, parse_json
from app.models.schemas import OrchestratorOutput, ResearcherOutput, AnalystOutput, CriticOutput

logger = logging.getLogger(__name__)

# ── ORCHESTRATOR ──────────────────────────────────────────────────────────────
def run_orchestrator(query: str) -> OrchestratorOutput:
    logger.info(f"Orchestrator: '{query}'")
    res = call_llm(
        'You are an Orchestrator Agent. Decompose the query into exactly 3 focused sub-topics.\nRespond ONLY with valid JSON: {"subtopics": ["topic1","topic2","topic3"], "rationale": "why"}',
        f'Research query: "{query}"'
    )
    data = parse_json(res, {"subtopics": ["Overview & context", "Key challenges", "Future outlook"], "rationale": "Default decomposition"})
    return OrchestratorOutput(subtopics=data.get("subtopics", []), rationale=data.get("rationale", ""))

# ── RESEARCHER ────────────────────────────────────────────────────────────────
def run_researcher(query: str, subtopics: list[str]) -> ResearcherOutput:
    logger.info(f"Researcher: {len(subtopics)} subtopics")
    res = call_llm(
        'You are a Researcher Agent. For each sub-topic write 2–3 sentences of dense, factual information.\nRespond ONLY with valid JSON: {"findings": {"sub-topic": "finding", ...}}',
        f'Query: "{query}"\nSub-topics: {", ".join(subtopics)}',
        temperature=0.2
    )
    data = parse_json(res, {"findings": {}})
    return ResearcherOutput(findings=data.get("findings", {}))

# ── ANALYST ───────────────────────────────────────────────────────────────────
def run_analyst(query: str, findings: dict[str, str]) -> AnalystOutput:
    logger.info("Analyst: extracting insights")
    findings_text = "\n".join(f"- {k}: {v}" for k, v in findings.items())
    res = call_llm(
        'You are an Analyst Agent. Identify 3–4 key insights and the single most important tension.\nRespond ONLY with valid JSON: {"insights": ["insight1", ...], "key_tension": "main contradiction"}',
        f'Query: "{query}"\nFindings:\n{findings_text}',
        temperature=0.4
    )
    data = parse_json(res, {"insights": ["Analysis complete"], "key_tension": "Insufficient data"})
    return AnalystOutput(insights=data.get("insights", []), key_tension=data.get("key_tension", ""))

# ── CRITIC ────────────────────────────────────────────────────────────────────
def run_critic(query: str, insights: list[str], key_tension: str) -> CriticOutput:
    logger.info("Critic: auditing quality")
    res = call_llm(
        'You are a Critic Agent. Identify exactly 2 gaps and assign confidence: HIGH, MEDIUM, or LOW.\nRespond ONLY with valid JSON: {"gaps": ["gap1","gap2"], "confidence": "HIGH|MEDIUM|LOW", "confidence_reason": "why"}',
        f'Query: "{query}"\nInsights: {"; ".join(insights)}\nKey tension: {key_tension}',
        temperature=0.2
    )
    data = parse_json(res, {"gaps": ["Data recency uncertain", "Limited source diversity"], "confidence": "MEDIUM", "confidence_reason": "Default fallback"})
    return CriticOutput(gaps=data.get("gaps", []), confidence=data.get("confidence", "MEDIUM"), confidence_reason=data.get("confidence_reason", ""))

# ── WRITER ────────────────────────────────────────────────────────────────────
def run_writer(query: str, findings: dict, insights: list[str], key_tension: str, gaps: list[str], confidence: str) -> str:
    logger.info("Writer: synthesising report")
    return call_llm(
        'You are a Writer Agent. Produce a polished intelligence report using these exact markdown sections:\n## Executive Summary\n## Key Findings\n## Critical Insights\n## Risks & Gaps\n## Conclusion\nBe concise and professional. 400–500 words.',
        f'Query: "{query}"\nFindings: {findings}\nInsights: {"; ".join(insights)}\nTension: {key_tension}\nGaps: {"; ".join(gaps)}\nConfidence: {confidence}',
        temperature=0.5
    )
