from app.utils.DateTimeUtil import get_current_timestamp, get_future_timestamp
from app.core.container import container   
from app.models.LoginRequestModel import LoginRequestModel
from fastapi import HTTPException
from app.core.security import hash_password, verify_password
from app.utils.SessionUtil import generate_session_id

class UserController:
 
    async def get_all_users(self):
        users_cursor = container.user_data.fetchAllUsers()
        users = []

        for user in users_cursor:
            user["_id"] = str(user["_id"])
            users.append(user)

        return users
    
    async def login(data: LoginRequestModel):
        userData = container.user_data.fetchUserByUsername(data.username)
        if userData :
            if verify_password(data.password, userData["password"]):
                container.sessionService.createSession(sessionData={
                    "session_id": generate_session_id(),
                    "user_id": str(userData["_id"]),
                    "created_at": get_current_timestamp(),
                    "expired_at": get_future_timestamp(hours=6)
                })
                return {"message": "Login successful"}
            else:
                raise HTTPException(status_code=401, detail="Invalid credentials")
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
    async def register(data: LoginRequestModel):
        existingUser = container.user_data.fetchUserByUsername(data.username)
        if existingUser:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        hashedPassword = hash_password(data.password)
        container.user_data.createUser(data.username, hashedPassword)
        return {"message": "User registered successfully"}
