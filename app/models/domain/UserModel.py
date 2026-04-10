from pydantic import BaseModel

class UserModel(BaseModel):
    username : str
    password : str 
    role : str
    email : str
    is_assigned : bool