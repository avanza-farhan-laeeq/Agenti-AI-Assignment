from typing import List, Optional

from pydantic import BaseModel

from app.schemas.feedback import FeedbackTranslation
from app.schemas.matrix import ClientMatrix
from app.schemas.review import StructuredReview


class IterationArtifacts(BaseModel):
    iteration: int

    proposal_markdown: str

    review: StructuredReview

    feedback: Optional[FeedbackTranslation] = None

    approved: bool = False

    total_cost: float = 0.0


class PipelineState(BaseModel):
    transcript_name: str

    current_iteration: int = 1

    matrix: Optional[ClientMatrix] = None

    iterations: List[IterationArtifacts] = []

    terminated: bool = False

    termination_reason: Optional[str] = None