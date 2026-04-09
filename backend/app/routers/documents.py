from fastapi import APIRouter, UploadFile, File, HTTPException  # FastAPI 核心组件
# APIRouter: 路由分组器，类似于蓝图，把相关接口组织在一起
# UploadFile: 处理文件上传的类型
# File(...): 声明参数为必传的文件
# HTTPException: 用于返回 HTTP 错误响应
from app.services.document_processor import process_and_store   # 导入文档处理函数

# 创建路由器，所有接口的 URL 都会自动加上 /api/documents 前缀
# tags 用于在 FastAPI 自动生成的文档页面中分组显示
router = APIRouter(prefix="/api/documents", tags=["documents"])

# 允许上传的文件类型白名单（用 set 集合，查找速度快）
ALLOWED_TYPES = {"pdf", "txt", "md", "markdown"}

@router.post("/upload")  # 装饰器：注册一个 POST 请求接口，完整路径为 /api/documents/upload
async def upload_document(file: UploadFile = File(...)):
    """
    文件上传接口：接收用户上传的文档，处理后存入向量数据库。
    File(...) 中的 ... 表示这个参数是必传的。
    """
    # 提取文件后缀名并转小写，如 "笔记.PDF" → "pdf"
    ext = file.filename.rsplit(".", 1)[-1].lower()
    
    # 检查文件类型是否在白名单中，不在则返回 400 错误
    if ext not in ALLOWED_TYPES:
        raise HTTPException(400, f"不支持的文件类型: {ext}")
    
    content = await file.read()  # 异步读取文件的全部二进制内容
    result = await process_and_store(content, file.filename)  # 调用处理函数：解析 → 切分 → 存储
    
    # 返回 JSON 响应，告诉前端上传结果
    return {
        "message": f"文件 {file.filename} 上传成功",
        "chunks": result["chunks"],  # 文档被切分成了多少个片段
    }