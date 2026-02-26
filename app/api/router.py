from fastapi import APIRouter
from app.controller.UserController import UserController
from app.controller.GlobalModelController import GlobalModelController
from app.controller.GlobalModelInfoController import GlobalModelInfoController
from app.controller.SessionController import SessionController
from app.models.GlobalModel import GlobalModel
from app.services.UserService import UserService
from app.services.SessionService import SessionService
from app.models.LoginRequestModel import LoginRequestModel
from app.models.WeightUpdateModel import WeightUpdateModel
from app.core.dependencies import getGlobalModelService
from app.services.GlobalModelService import GlobalModelService
from app.models.api_request.ModelInfoRequestModel import ModelInfoRequestModel
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.dependencies import getUserService , getSessionService, getGlobalModel, getGlobalModelInfoService

router = APIRouter()
security = HTTPBearer(auto_error=False)

#Route for user data
@router.get("/users")
async def get_users(service: UserService = Depends(getUserService)):
    return await UserController.get_all_users(service)
@router.post("/login")
async def login(data: LoginRequestModel, service: UserService = Depends(getUserService), sessionService: SessionService = Depends(getSessionService)):
    return await UserController.login(data, service, sessionService)
@router.post("/register")
async def register(data: LoginRequestModel, service: UserService = Depends(getUserService)):
    return await UserController.register(data, service)

@router.get("/model/info")
async def get_model_info(globalModelInfoService = Depends(getGlobalModelInfoService),auth : HTTPAuthorizationCredentials = Depends(security)):
    print(auth)
    return await GlobalModelInfoController.getModelInfo(auth=auth,globalModelInfoService=globalModelInfoService)

#router.post("/update_param")(GlobalModelController.update_param)

#Route for session data
@router.get("/sessions")
async def get_sessions(service: SessionService = Depends(getSessionService)):
    return await SessionController.getAllSession(service)


#Route for efficientnet backbone download
@router.get("/model/download")
async def download_global_model(model : str = "global", auth : HTTPAuthorizationCredentials = Depends(security)):
    return await GlobalModelController.donwloadGlobalModel(modelType=model, auth=auth)
#Route for global model weight (classifier) download
@router.get("/model/weight")
async def get_current_weight(auth : HTTPAuthorizationCredentials = Depends(security)):
    return await GlobalModelController.getCurrentWeightForClient(auth=auth)

@router.post("/model/weight")
async def update_param(data : WeightUpdateModel, globalModelService : GlobalModelService = Depends(getGlobalModelService)):
    return await GlobalModelController.update_param( data, globalModelService= globalModelService)

@router.get("/weights")
async def get_weights(globalModelService = Depends(getGlobalModelService)):
    return await GlobalModelController.get_list_weight(globalModelService= globalModelService)



@router.get("/model/update")
async def update_global_model(globalModelService : GlobalModelService = Depends( getGlobalModelService ), globalModel : GlobalModel = Depends(getGlobalModel) ):
    return await GlobalModelController.updateGlobalModel(globalModelService= globalModelService, globalModel= globalModel)
