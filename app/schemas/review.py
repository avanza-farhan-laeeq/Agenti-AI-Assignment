from typing import List, Literal, Optional

from pydantic import BaseModel


Severity = Literal[
    "low",
    "medium",
    "high",
    "critical"
]

Recommendation = Literal[
    "approve",
    "revise",
    "escalate_to_human"
]


class ReviewIssue(BaseModel):
    severity: Severity

    location: str

    description: str

    suggested_fix: str


class ReviewRisk(BaseModel):
    risk: str

    mitigation: Optional[str] = None


class StructuredReview(BaseModel):
    issues: List[ReviewIssue]

    risks: List[ReviewRisk]

    recommendation: Recommendation