from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
import os
from app.helper.AuthError import InvalidTokenError, NoTokenProvidedError
from fastapi.security import HTTPAuthorizationCredentials

def create_jwt_access_token(data: dict, expires_delta: Optional[timedelta] = timedelta(hours=3)):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return {
        "token": jwt.encode(to_encode, os.getenv("SECRET_KEY"), algorithm=os.getenv("ALGORITHM")),
        "expires_at": expire.timestamp()
    }

def verify_jwt_access_token(auth: Optional[HTTPAuthorizationCredentials]):
    if auth is None or auth.credentials is None:
        raise NoTokenProvidedError("Missing authentication token")
    try:
        payload = jwt.decode(auth.credentials, os.getenv("SECRET_KEY"), algorithms=[os.getenv("ALGORITHM")])
        return payload
    except jwt.JWTError:
        raise InvalidTokenError("Invalid jwt token")