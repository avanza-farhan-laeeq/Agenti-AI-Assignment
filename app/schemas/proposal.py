from pydantic import BaseModel

class Proposal(BaseModel):
    markdown: str
