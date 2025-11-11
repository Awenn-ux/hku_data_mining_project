"""
HKU 智能助手 - 主应用
"""
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from pathlib import Path

from app.core.config import settings
from app.core.logging import log
from app.db.mongodb import db_manager
from app.db.vector_store import vector_store

# 导入路由
from app.api.routers import auth, chat, knowledge, email, system


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    log.info(f"正在启动 {settings.APP_NAME}...")
    
    try:
        # 连接数据库
        await db_manager.connect_to_database()
        
        # 初始化向量数据库
        vector_store.initialize()
        
        log.info(f"{settings.APP_NAME} 启动成功！")
    except Exception as e:
        log.error(f"启动失败: {e}")
        raise
    
    yield
    
    # 关闭
    log.info("正在关闭应用...")
    await db_manager.close_database_connection()
    log.info("应用已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="HKU 学生智能助手 - 集成学校知识库和个人邮箱的 AI 问答系统",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    docs_url=f"{settings.API_PREFIX}/docs",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    lifespan=lifespan
)


# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求 ID 中间件
@app.middleware("http")
async def add_request_id_middleware(request: Request, call_next):
    """为每个请求添加唯一 ID"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    with log.contextualize(request_id=request_id):
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        except Exception as e:
            log.exception("未处理的异常")
            return JSONResponse(
                status_code=500,
                content={
                    "code": 500,
                    "message": "内部服务器错误",
                    "data": None,
                    "trace_id": request_id
                }
            )


# 异常处理器
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """HTTP 异常处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "message": exc.detail,
            "data": None
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """请求验证异常处理"""
    return JSONResponse(
        status_code=422,
        content={
            "code": 422,
            "message": "请求参数验证失败",
            "data": {
                "errors": exc.errors()
            }
        }
    )


# 注册路由
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(chat.router, prefix=settings.API_PREFIX)
app.include_router(knowledge.router, prefix=settings.API_PREFIX)
app.include_router(email.router, prefix=settings.API_PREFIX)
app.include_router(system.router, prefix=settings.API_PREFIX)

# 静态文件服务（前端构建产物）
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    # 挂载静态文件目录（JS、CSS、图片等）
    if (frontend_dist / "assets").exists():
        app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")
    
    # 根路径返回前端页面
    @app.get("/")
    async def serve_frontend():
        """服务前端页面"""
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        return {
            "code": 0,
            "message": f"欢迎使用 {settings.APP_NAME}",
            "data": {
                "service": settings.APP_NAME,
                "version": settings.VERSION,
                "docs": f"{settings.API_PREFIX}/docs",
                "status": "running"
            }
        }
    
    # SPA 路由：所有非 API 路径都返回前端页面（必须在最后）
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """SPA 路由处理 - 必须在所有 API 路由之后"""
        # 如果是 API 路径，不应该到这里
        if full_path.startswith(settings.API_PREFIX.lstrip("/")):
            return JSONResponse(
                status_code=404,
                content={"code": 404, "message": "API 端点不存在", "data": None}
            )
        
        # 检查是否是静态资源文件
        static_file = frontend_dist / full_path
        if static_file.exists() and static_file.is_file():
            return FileResponse(str(static_file))
        
        # 其他路径返回前端 index.html（SPA 路由）
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        
        return JSONResponse(
            status_code=404,
            content={"code": 404, "message": "页面不存在", "data": None}
        )
else:
    # 如果没有前端构建产物，返回 API 信息
    @app.get("/")
    async def root():
        """根路径"""
        return {
            "code": 0,
            "message": f"欢迎使用 {settings.APP_NAME}",
            "data": {
                "service": settings.APP_NAME,
                "version": settings.VERSION,
                "docs": f"{settings.API_PREFIX}/docs",
                "status": "running",
                "note": "前端未构建，请运行: cd frontend && npm run build"
            }
        }


# 如果直接运行此文件
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

