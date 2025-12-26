from app.core.container import container   
from app.models.LoginRequestModel import LoginRequestModel
from fastapi import HTTPException
from app.core.security import hash_password, verify_password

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
