from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=500)

class OrchestratorOutput(BaseModel):
    subtopics: list[str]
    rationale: str

class ResearcherOutput(BaseModel):
    findings: dict[str, str]

class AnalystOutput(BaseModel):
    insights: list[str]
    key_tension: str

class CriticOutput(BaseModel):
    gaps: list[str]
    confidence: ConfidenceLevel
    confidence_reason: str

class PipelineTrace(BaseModel):
    orchestrator: Optional[OrchestratorOutput] = None
    researcher: Optional[ResearcherOutput] = None
    analyst: Optional[AnalystOutput] = None
    critic: Optional[CriticOutput] = None

class ResearchResponse(BaseModel):
    query: str
    report: str
    confidence: ConfidenceLevel
    trace: PipelineTrace
