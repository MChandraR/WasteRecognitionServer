from pydantic import BaseModel

class TrainingSessionResponse(BaseModel):
    session_id: str
    user_id: str
    weight_id : str
    num_data : int
    label_count : list[int]
    average_loss : float
    loss : list[float]
    created_at: str
    status: str