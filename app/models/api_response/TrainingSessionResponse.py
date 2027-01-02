from typing import Optional
from pydantic import BaseModel

class TrainingSessionResponse(BaseModel):
    session_id: str
    user_id: str
    weight_id : str
    num_data : int
    label_count : list[int]
    init_loss : float
    training_loss : list[float]
    final_loss : float
    status: str
    training_time : int
    memory_usage : list[int]
    energy_usage : list[int]
    model_version : str
    init_accuracy : float
    final_accuracy : float
    local_accuracy : float
    created_at: int
    scenario_id : Optional[str] = None
    round_id : Optional[str] = None
    round_number : Optional[int] = None
    pure_training_time : Optional[int] = None
    native_memory_usage : Optional[list[int]] = None
    cpu_usage : Optional[list[float]] = None
    battery_voltage_mv : Optional[int] = None
    upload_bytes : Optional[int] = None
    download_bytes : Optional[int] = None
    download_latency_ms : Optional[int] = None
    dataset_seed : Optional[int] = None