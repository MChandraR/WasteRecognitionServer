from app.models.LoginRequestModel import LoginRequestModel
from app.services.UserService import UserService
from app.models.api_response.ResponseBody import ResponseBody
from app.models.api_response.LoginResponseModel import LoginResponseModel

class UserController:
    @staticmethod
    async def get_all_users(userService: UserService):
        return await userService.getAllUser()

    @staticmethod
    async def login(data: LoginRequestModel, userService: UserService, sessionService: UserService)-> ResponseBody[LoginResponseModel]:
        user_data = await userService.login(data.username, data.password, sessionService)
        return ResponseBody[LoginResponseModel](
            status=200,
            message="Login successful",
            data=LoginResponseModel(
                userId=str(user_data["id"]),
                authToken=user_data["token"],
                expiresAt=user_data["expiresAt"]
            )
        )

    @staticmethod
    async def register(data: LoginRequestModel, userService: UserService):
        await userService.register(data.username, data.password)
        return {"message": "User registered successfully"}
