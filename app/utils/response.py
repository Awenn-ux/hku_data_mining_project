"""
统一响应格式
"""
from typing import Any, Optional
from fastapi.responses import JSONResponse


class APIResponse:
    """统一 API 响应格式"""
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "操作成功",
        code: int = 0
    ) -> dict:
        """成功响应"""
        return {
            "code": code,
            "message": message,
            "data": data
        }
    
    @staticmethod
    def error(
        message: str = "操作失败",
        code: int = 1,
        data: Any = None
    ) -> dict:
        """错误响应"""
        return {
            "code": code,
            "message": message,
            "data": data
        }
    
    @staticmethod
    def json_response(
        data: Any = None,
        message: str = "操作成功",
        code: int = 0,
        status_code: int = 200
    ) -> JSONResponse:
        """JSON 响应"""
        return JSONResponse(
            status_code=status_code,
            content={
                "code": code,
                "message": message,
                "data": data
            }
        )

