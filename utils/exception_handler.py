# 本文件为全局异常处理文件的注册
from fastapi.exceptions import RequestValidationError, HTTPException
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from starlette import status
from starlette.requests import Request
from utils.exception import AppBaseException, _error_response


# ==================== 3. 注册函数（接收 app 形参） ====================

def register_exception_handler(app):
    """
        集中注册所有全局异常处理器。
        在 main.py 中仅需调用: register_exception_handler(app)
    """

    # --- 3.1 自定义业务异常 ---
    @app.exception_handler(AppBaseException)
    async def app_exception_handler(request: Request, exc: AppBaseException):
        # logger.warning(
        #     "BusinessError | code=%s | msg=%s | url=%s",
        #     exc.error_code, exc.message, request.url,
        # )
        return _error_response(
            status_code=exc.status_code,
            message=exc.message,
            error_code=exc.error_code,
        )

    # --- 3.2 Starlette/FastAPI HTTPException ---
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        # logger.warning(
        #     "HTTPException | status=%s | detail=%s | url=%s",
        #     exc.status_code, exc.detail, request.url,
        # )
        return _error_response(
            status_code=exc.status_code,
            message=str(exc.detail),
        )

    # --- 3.3 Pydantic 请求校验失败 (422) ---
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # logger.error("ValidationError | errors=%s | url=%s", exc.errors(), request.url)
        return _error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="请求参数校验失败",
            error_code="VALIDATION_ERROR",
            detail=exc.errors(),
        )

    # --- 3.4 数据库完整性约束异常 (409 Conflict) ---
    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        # 注意：不要将 str(exc) 直接暴露给前端，避免泄露表结构
        # logger.warning("DB IntegrityError | url=%s | detail=%s", request.url, exc.orig)
        return _error_response(
            status_code=status.HTTP_409_CONFLICT,
            message="数据已存在或违反约束",
            error_code="DB_INTEGRITY_ERROR",
        )

    # --- 3.5 数据库连接/操作异常 (503 Service Unavailable) ---
    @app.exception_handler(OperationalError)
    async def db_operational_error_handler(request: Request, exc: OperationalError):
        # logger.error("DB OperationalError | url=%s | detail=%s", request.url, exc.orig)
        return _error_response(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            message="数据库服务暂时不可用",
            error_code="DB_OPERATIONAL_ERROR",
        )


    # --- 3.6 兜底：未预期异常 (500) ---
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        # logger.exception("UnhandledException | url=%s", request.url)
        return _error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="服务器内部错误",
            error_code="INTERNAL_ERROR",
        )


