from fastapi import Depends
from app.controller.UserController import UserController
from app.core.dependencies import getUserService
from app.services import UserService

def UserRoute(router):
    @router.get("/api/users")
    async def get_user_info(service: UserService = Depends(getUserService)):
        return await UserController.getUsersInformation(service)