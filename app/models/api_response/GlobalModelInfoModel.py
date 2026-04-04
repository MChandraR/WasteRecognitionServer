from pydantic import BaseModel

class GlobalModelInfoModel(BaseModel):
    model_name : str
    model_version : str
    accuracy : str
    last_updated : str
    id : str