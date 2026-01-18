from app.models.LoginRequestModel import LoginRequestModel
from app.services.UserService import UserService

class UserController:
    @staticmethod
    async def get_all_users(userService: UserService):
        return await userService.getAllUser()

    @staticmethod
    async def login(data: LoginRequestModel, userService: UserService, sessionService: UserService):
        user_data = await userService.login(data.username, data.password, sessionService)
        return {
            "message": "Login successful", 
            "user_id": str(user_data["_id"]),
            "token": user_data["token"]
            }

    @staticmethod
    async def register(data: LoginRequestModel, userService: UserService):
        await userService.register(data.username, data.password)
        return {"message": "User registered successfully"}
