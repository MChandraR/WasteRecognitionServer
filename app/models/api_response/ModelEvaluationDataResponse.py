from pydantic import BaseModel
from typing import Optional

class ModelEvaluationDataResponse(BaseModel):
    _id : Optional[str] = None
    accuracy : list[float]
    error_rate : list[float]
    recall : list[float]
    precision : list[float]
    f1_score : list[float]
    loss : float = 0.0
    confusion_matrix : list[list[float]]
    model_version : Optional[str] = None
    created_at : Optional[int] = None
    scenario_id : Optional[str] = None
    round_id : Optional[str] = None
    round_number : Optional[int] = None