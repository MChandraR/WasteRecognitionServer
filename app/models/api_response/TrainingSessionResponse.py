from pydantic import BaseModel

class TrainingSessionResponse(BaseModel):
    session_id: str
    user_id: str
    weight_id : str
    num_data : int
    label_count : list[int]
    last_loss : float
    loss : list[float]
    training_time : int
    energy_usage : list[int]
    memory_usage : list[int]
    status: str
    model_version : str
    created_at: int