from typing import Optional
from pydantic import BaseModel


class CreateScenarioRequest(BaseModel):
    name: str
    description: Optional[str] = ""


class CreateRoundRequest(BaseModel):
    round_number: Optional[int] = None


class RenameScenarioRequest(BaseModel):
    name: str
    description: Optional[str] = None
