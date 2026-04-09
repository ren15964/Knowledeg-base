from fastapi import FastAPI                             # FastAPI 框架的核心类
from fastapi.middleware.cors import CORSMiddleware       # 跨域中间件
from app.routers import chat, documents                  # 导入我们写的两个路由模块

# 创建 FastAPI 应用实例，title 和 version 会显示在自动生成的 API 文档页面上
app = FastAPI(title="个人知识库 API", version="1.0.0")

# ========== 跨域配置（CORS）==========
# 浏览器安全策略：前端（localhost:5173）和后端（localhost:8000）端口不同，属于「跨域」
# 不配置 CORS 的话，前端的 fetch/axios 请求会被浏览器拦截
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 允许哪些前端地址访问，Vite 默认端口是 5173
    allow_credentials=True,                   # 允许携带 Cookie
    allow_methods=["*"],                      # 允许所有 HTTP 方法（GET、POST 等）
    allow_headers=["*"],                      # 允许所有请求头
)

# ========== 注册路由 ==========
# 把 chat 和 documents 模块的路由「挂载」到 app 上，这样它们定义的接口才能生效
app.include_router(chat.router)       # 挂载聊天相关接口（/api/chat/...）
app.include_router(documents.router)  # 挂载文档相关接口（/api/documents/...）

@app.get("/")  # 根路径的 GET 请求，用于快速检查服务是否正常运行
def root():
    return {"message": "知识库 API 运行中 🚀"}  # 浏览器访问 http://localhost:8000 会看到这个