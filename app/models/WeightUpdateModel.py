from typing import Optional
from pydantic import BaseModel

class WeightUpdateModel(BaseModel):
    num_sample: int
    label_count : list[int]
    weights: str
    bias : str
    init_loss : float
    final_loss : float
    training_loss : list[float]
    training_time : int
    memory_usage : list[int]
    energy_usage : list[int]
    init_accuracy : float
    final_accuracy : float
    local_accuracy : float
    learning_rate : float
    pure_training_time : Optional[int] = None
    native_memory_usage : Optional[list[int]] = None
    cpu_usage : Optional[list[float]] = None
    battery_voltage_mv : Optional[int] = None
    upload_bytes : Optional[int] = None
    download_bytes : Optional[int] = None
    download_latency_ms : Optional[int] = None
    dataset_seed : Optional[int] = None


