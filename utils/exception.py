# 本文件为全局异常处理文件

# import logging
from typing import Optional
from fastapi.responses import JSONResponse

# logger = logging.getLogger(__name__)


# ==================== 1. 自定义业务异常基类 ====================
class AppBaseException(Exception):
    """
    所有业务异常的基类。
    携带结构化字段，与 HTTP 协议解耦，可在 service 层直接抛出。
    """
    def __init__(self, message: str, error_code: str, status_code: int = 400):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


# 示例：按需扩展具体业务异常
class ResourceNotFoundError(AppBaseException):
    def __init__(self, resource: str = "资源"):
        super().__init__(
            message=f"{resource}不存在",
            error_code="RESOURCE_NOT_FOUND",
            status_code=404,
        )


# ==================== 2. 统一错误响应构造 ====================
def _error_response(
    status_code: int,
    message: str,
    error_code: Optional[str] = None,
    detail: object = None,
) -> JSONResponse:
    """
    统一错误响应格式，确保前端只需解析一种结构。
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "code": error_code or str(status_code),
            "msg": message,
            "data": detail,
        },
    )


