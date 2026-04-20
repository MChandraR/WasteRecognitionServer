from pydantic import BaseModel

class WeightUpdateModel(BaseModel):
    num_sample: int
    label_count : list[int]
    weights: str
    bias : str
    last_loss : float
    loss : list[float]
    training_time : int
    memory_usage : list[int]
    energy_usage : list[int]


