from fastapi import APIRouter
from app.controller.SessionController import SessionController
from app.services.SessionService import SessionService
from fastapi import Depends
from app.core.dependencies import  getSessionService
from app.api.route.GlobalModelRoute import GlobalModelRoute
from app.api.route.AuthRoute import AuthRoute
from app.api.route.UserRoute import UserRoute
from app.api.route.TrainingRoute import TrainingRoute
from app.api.route.FileStreamRoute import FileStreamRoute
from fastapi import Request

router = APIRouter()

#Route for session data
@router.get("/sessions")
async def get_sessions(service: SessionService = Depends(getSessionService)):
    return await SessionController.getAllSession(service)

#Handle route for global model info
GlobalModelRoute(router)
#Handle route for authentication
AuthRoute(router)
FileStreamRoute(router)
UserRoute(router)
TrainingRoute(router)