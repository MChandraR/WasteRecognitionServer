from app.core.container import container   
from app.models.LoginRequestModel import LoginRequestModel
from fastapi import HTTPException

class UserController:
    def __init__(self):
        self.user_data_service = container.user_data

    async def get_users(self):
        users_cursor = self.user_data_service.fetchAllUsers()
        users = []

        for user in users_cursor:
            user["_id"] = str(user["_id"])
            users.append(user)

        return users
    
    async def login(data: LoginRequestModel):
        if data.username == "admin" and data.password == "password":
            return {"status": "success", "message": "Login successful"}

        raise HTTPException(status_code=401, detail="Invalid credentials")
