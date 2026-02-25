from fastapi import HTTPException, status
from fastapi.responses import JSONResponse

class InvalidTokenError(Exception):
    pass  

def handleAuthErrors(app):
    @app.exception_handler(InvalidTokenError)
    async def invalid_token_exception_handler(request, exc):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"status" : 401 ,"message": "Invalid or expired authentication token."},
        )