from typing import Optional
from pydantic import BaseModel

from app.utils.DateTimeUtil import get_current_timestamp

class TrainingSessionModel(BaseModel):
    session_id: str
    user_id: str
    weight_id : str
    num_data : int
    label_count : list[int]
    init_loss : float
    training_loss : list[float]
    final_loss : float
    created_at: str
    status: str
    memory_usage : list[int]
    training_time : int
    energy_usage : list[int]
    model_version : str = "-"
    init_accuracy : float
    final_accuracy : float
    local_accuracy : float
    created_at : int = get_current_timestamp()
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