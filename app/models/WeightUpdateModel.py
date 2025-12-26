from pydantic import BaseModel

class WeightUpdate(BaseModel):
    weights: str


