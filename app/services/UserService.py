from app.repositories.UserRepository import UserRepository
from app.core.security import verify_password
from app.helper.UserError import InvalidCredentialsError, UserAlreadyExistsError
from app.services.SessionService import SessionService
from app.core.security import hash_password
from app.utils.DataUtil import pydantic_dict
from app.models.domain.UserModel import UserModel
from bson import ObjectId

class UserService():
    def __init__(self, userRepository: UserRepository):
        super().__init__()
        self.userRepository = userRepository
    
    async def getUsersInfo(self):
        userCount = self.userRepository.countUsers()
        return userCount

    async def getAllUser(self) -> list[UserModel]:
        userData = self.userRepository.fetchAll().to_list()
        return [
            {**x, "id": str(x["_id"])} for x in userData
        ]
    
    async def fetchUserByUsername(self, username: str):
        return self.userRepository.fetchByField("username", username)
    
    async def login(self, username: str, password: str, sessionService: SessionService):
        userData = self.userRepository.fetchByField("username", username)
        userData = pydantic_dict(userData) if userData else None
        if userData and verify_password(password, userData["password"]):
            newSession = await sessionService.createSession(userData["id"])
            userData["token"] = newSession["token"] 
            userData["expiresAt"] = newSession["expires_at"]
            return userData
        return None
    
    async def registerNewUser(self, userData: UserModel) -> bool:
        isUserAlreadyExits = self.userRepository.fetchByField("username", userData.username)
        if isUserAlreadyExits:  return False
        userData.password = hash_password(userData.password)
        self.userRepository.createUser(userData.dict())
        return True