from fastapi import Depends
from app.controller.UserController import UserController
from app.core.dependencies import getUserService
from app.services import UserService
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import Response

auth = HTTPBearer(auto_error=False)

def UserRoute(router):
    @router.get("/api/users/count")
    async def get_user_info(response : Response, service: UserService = Depends(getUserService)):
        return await UserController.getUsersInformation(service, response)
    
    @router.get("/api/users")
    async def get_user_info(response : Response, userService: UserService = Depends(getUserService), auth : HTTPAuthorizationCredentials = Depends(auth)):
        return await UserController.getAllUserData(response=response, auth=auth, userService=userService)
    