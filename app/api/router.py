from fastapi import APIRouter
from app.controller.UserController import UserController

userController = UserController

router = APIRouter()
router.get("/status")(userController().get_users)