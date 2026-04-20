from pydantic import BaseModel
from typing import Optional

class GlobalModelInfoModel(BaseModel):
    model_name : str
    model_version : str
    accuracy : str
    last_updated : str
    id : Optional[str]