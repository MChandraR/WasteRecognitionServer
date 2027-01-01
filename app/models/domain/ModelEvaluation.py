from pydantic import BaseModel
from pymongo.auth import Optional

class ModelEvaluation(BaseModel):
    accuracy : list[float]
    error_rate : list[float]
    recall : list[float]
    precision : list[float]
    f1_score : list[float]
    confusion_matrix : list[list[float]]
    model_version : Optional[str] = None
    created_at : Optional[int] = None