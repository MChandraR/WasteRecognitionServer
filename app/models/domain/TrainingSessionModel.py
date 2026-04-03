from pydantic import BaseModel

class TrainingSessionModel(BaseModel):
    session_id: str
    user_id: str
    weight_id : str
    created_at: str
    status: str