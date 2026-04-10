from fastapi import Depends
from app.controller.UserController import UserController
from app.core.dependencies import getUserService
from app.services import UserService
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import Response

auth = HTTPBearer(auto_error=False)

def UserRoute(router):
    @router.get("/api/users")
    async def get_user_info(service: UserService = Depends(getUserService)):
        return await UserController.getUsersInformation(service)
    
    @router.get("/api/user/eligibility")
    async def get_current_user_info(auth: HTTPAuthorizationCredentials = Depends(auth), service: UserService = Depends(getUserService)):
        return await UserController.getCurrentUserEligibility(auth=auth, service=service)