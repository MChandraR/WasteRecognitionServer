from fastapi import APIRouter
from app.controller.UserController import UserController
from app.controller.GlobalModelController import GlobalModelController

router = APIRouter()
router.get("/status")(UserController.get_all_users)

#Route for user data
router.get("/users")(UserController.get_all_users)
router.post("/login")(UserController.login)
router.post("/register")(UserController.register)

#Route for global model
router.get("/get_weight")(GlobalModelController.get_weight)
router.post("/update_param")(GlobalModelController.update_param)
