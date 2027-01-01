from typing import Optional
from pydantic import BaseModel, Field


class RoundModel(BaseModel):
    round_id: str
    round_number: int
    status: str = "active"
    created_at: int
    completed_at: Optional[int] = None


class ScenarioModel(BaseModel):
    name: str
    description: Optional[str] = ""
    status: str = "active"
    created_at: int
    completed_at: Optional[int] = None
    rounds: list[RoundModel] = Field(default_factory=list)
