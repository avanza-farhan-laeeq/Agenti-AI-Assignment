from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


ConfidenceLevel = Literal[
    "high",
    "medium",
    "low",
    "contradicted"
]


class MatrixItem(BaseModel):
    statement: str = Field(
        ...,
        description="1-2 sentence factual claim extracted from intake or transcript"
    )

    confidence: ConfidenceLevel

    source_excerpt: str = Field(
        ...,
        description="Short supporting quote from transcript or intake"
    )

    contradiction_note: Optional[str] = Field(
        default=None,
        description="Required if confidence is contradicted"
    )


class MatrixDimension(BaseModel):
    pain_points: List[MatrixItem] = Field(default_factory=list)

    desired_state: List[MatrixItem] = Field(default_factory=list)

    success_criteria: List[MatrixItem] = Field(default_factory=list)

    risks_unknowns: List[MatrixItem] = Field(default_factory=list)


class ClientMatrix(BaseModel):
    business: MatrixDimension

    technical: MatrixDimension

    operational: MatrixDimension

    strategic: MatrixDimension