from typing import Optional
from pydantic import BaseModel

class ClassifierParamModel(BaseModel):
    weights : list[list[float]]
    bias : list[float]
    scenario_id : Optional[str] = None
    round_id : Optional[str] = None
    round_number : Optional[int] = None