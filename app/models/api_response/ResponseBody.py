from pydantic import BaseModel
from typing import Generic, TypeVar

T = TypeVar('T')

class ResponseBody(BaseModel, Generic[T]):
    status : int
    message : str
    data : T