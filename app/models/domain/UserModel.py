from pydantic import BaseModel
from typing import Optional

class UserModel(BaseModel):
    _id : str 
    username : str
    password : str 
    role : str
    email : str
    is_assigned : bool