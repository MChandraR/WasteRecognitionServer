from pydantic import BaseModel

class ModelEvaluation(BaseModel):
    accuracy : list[float]
    error_rate : list[float]
    recall : list[float]
    precision : list[float]
    f1_score : list[float]
    confusion_matrix : list[list[float]]