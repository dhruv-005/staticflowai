
from fastapi import HTTPException

class StaticFlowAIError(Exception):
    def __init__(self, message: str, code: str = "STATICFLOWAI_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.details = {}

class AuthenticationError(StaticFlowAIError):
    def __init__(self, message: str = "Authentication failed", **kwargs):
        super().__init__(message, "AUTHENTICATION_ERROR", 401)

class AuthorizationError(StaticFlowAIError):
    def __init__(self, message: str = "Authorization failed", **kwargs):
        super().__init__(message, "AUTHORIZATION_ERROR", 403)

class DatabaseError(StaticFlowAIError):
    def __init__(self, message: str = "Database error", **kwargs):
        super().__init__(message, "DATABASE_ERROR", 500)

def register_exception_handlers(app):
    from fastapi import JSONResponse
    @app.exception_handler(StaticFlowAIError)
    def error_handler(request, exception):
        return JSONResponse(
            status_code=exception.status_code,
            content={"error": exception.code, "message": exception.message}
        )
