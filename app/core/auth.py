from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException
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
    
def decode_jwt_access_token(token: str):
    try:
        # Decode token menggunakan SECRET_KEY dan ALGORITHM yang sama saat pembuatan
        payload = jwt.decode(
            token, 
            os.getenv("SECRET_KEY"), 
            algorithms=[os.getenv("ALGORITHM")]
        )
        
        # Ambil user_id dari payload
        user_id: str = payload.get("user_id")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token tidak memiliki user_id"
            )
            
        return user_id

    except jwt.ExpiredSignatureError:
        # Token sudah kadaluarsa (berdasarkan field "exp")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sudah kadaluarsa"
        )
    except jwt.InvalidTokenError:
        # Token tidak valid (salah key, format rusak, dll)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid"
        )