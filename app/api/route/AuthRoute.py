from fastapi import Depends
from app.controller.UserController import UserController
from app.core.dependencies import getSessionService, getUserService
from app.models.LoginRequestModel import LoginRequestModel
from app.services import SessionService, UserService


def AuthRoute(router):
    #Route for user data
    @router.get("/api/users")
    async def get_users(service: UserService = Depends(getUserService)):
        return await UserController.get_all_users(service)
    
    @router.post("/api/login")
    async def login(data: LoginRequestModel, service: UserService = Depends(getUserService), sessionService: SessionService = Depends(getSessionService)):
        return await UserController.login(data, service, sessionService)
    
    @router.post("/api/register")
    async def register(data: LoginRequestModel, service: UserService = Depends(getUserService)):
        return await UserController.register(data, service)
