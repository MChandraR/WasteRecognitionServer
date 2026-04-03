from app.models.LoginRequestModel import LoginRequestModel
from app.services.UserService import UserService
from app.models.api_response.ResponseBody import ResponseBody
from app.models.api_response.LoginResponseModel import LoginResponseModel
from app.models.api_response.UsersInformation import UsersInformation

class UserController:
    @staticmethod
    async def getUsersInformation(userService: UserService)->ResponseBody[UsersInformation]:
        total_users = await userService.getUsersInfo()
        print("Total users:", total_users)
        return ResponseBody[UsersInformation](
            status=200,
            message="Users information retrieved successfully",
            data=UsersInformation(total_users=total_users)
        )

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
