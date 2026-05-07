from typing import List

from pydantic import BaseModel


class FeedbackDirective(BaseModel):
    category: str

    instruction: str

    priority: str

    rationale: str


class FeedbackTranslation(BaseModel):
    summary: str

    directives: List[FeedbackDirective]