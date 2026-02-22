from app.repositories.UserRepository import UserRepository
from app.core.security import verify_password
from app.helper.UserError import InvalidCredentialsError, UserAlreadyExistsError
from app.services.SessionService import SessionService
from app.core.security import hash_password

class UserService():
    def __init__(self, userRepository: UserRepository):
        super().__init__()
        self.userRepository = userRepository

    async def getAllUser(self):
        return self.userRepository.fetchAll()
    
    async def fetchUserByUsername(self, username: str):
        return self.userRepository.fetchByField("username", username)
    
    async def login(self, username: str, password: str, sessionService: SessionService):
        userData = self.userRepository.fetchByField("username", username)
        if userData and verify_password(password, userData["password"]):
            newSession = await sessionService.createSession(userData["_id"])
            userData["token"] = newSession["token"] 
            return userData
        raise InvalidCredentialsError("Invalid username or password")
    
    async def register(self, username: str, password: str):
        userData = self.userRepository.fetchByField("username", username)
        if userData:
            raise UserAlreadyExistsError("User already exists")
        self.userRepository.createUser(username, hash_password(password))