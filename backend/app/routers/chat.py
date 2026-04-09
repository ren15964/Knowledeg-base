from fastapi import APIRouter                          # 路由分组器
from fastapi.responses import StreamingResponse         # 流式响应类，用于 SSE
from pydantic import BaseModel                          # 数据模型基类，用于定义请求体的结构和校验
from app.services.retriever import retrieve_and_answer, retrieve_and_stream  # 导入 RAG 检索函数
import json                                             # JSON 序列化工具

# 创建聊天路由器，所有接口以 /api/chat 开头
router = APIRouter(prefix="/api/chat", tags=["chat"])

class ChatRequest(BaseModel):
    """
    请求体数据模型（Pydantic）：
    FastAPI 会自动根据这个类来校验前端发来的 JSON 数据。
    如果字段类型不对或缺少必填字段，会自动返回 422 错误。
    """
    question: str              # 必填：用户的问题
    chat_history: str = ""     # 可选：对话历史，默认为空字符串
    collection: str = "default"  # 可选：知识库集合名，默认 "default"

@router.post("/")              # POST /api/chat/ → 普通对话接口
async def chat(req: ChatRequest):
    """普通对话接口：一次性返回完整回答（非流式）"""
    result = await retrieve_and_answer(
        req.question, req.chat_history, req.collection
    )
    return result              # FastAPI 自动将 dict 转为 JSON 响应

@router.post("/stream")        # POST /api/chat/stream → 流式对话接口
async def chat_stream(req: ChatRequest):
    """
    流式对话接口（SSE - Server-Sent Events）：
    LLM 每生成一小段文字，就实时推送给前端，实现「打字机」效果。
    """
    async def event_generator():
        """异步生成器：逐个产出 SSE 格式的数据帧"""
        async for token in retrieve_and_stream(
            req.question, req.chat_history, req.collection
        ):
            # SSE 格式要求：每条消息以 "data: " 开头，以两个换行结尾
            # ensure_ascii=False 保证中文不会被转义成 \uXXXX
            yield f"data: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"
        # 发送结束标志，告诉前端「回答完毕」
        yield "data: [DONE]\n\n"

    # StreamingResponse 会持续发送数据，而不是等全部生成完再一次性返回
    return StreamingResponse(
        event_generator(),                    # 传入异步生成器
        media_type="text/event-stream",       # 设置响应类型为 SSE
    )