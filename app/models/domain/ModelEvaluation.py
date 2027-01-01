from typing import Optional
from pydantic import BaseModel

class ModelEvaluation(BaseModel):
    accuracy : list[float]
    error_rate : list[float]
    recall : list[float]
    precision : list[float]
    f1_score : list[float]
    loss : Optional[float] = 0.0
    confusion_matrix : list[list[float]]
    model_version : Optional[str] = None
    created_at : Optional[int] = None
    scenario_id : Optional[str] = None
    round_id : Optional[str] = None
    round_number : Optional[int] = None