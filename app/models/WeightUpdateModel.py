from pydantic import BaseModel

class WeightUpdateModel(BaseModel):
    num_sample: int
    label_count : list[int]
    weights: str
    bias : str
    average_loss : float
    loss : list[float]


