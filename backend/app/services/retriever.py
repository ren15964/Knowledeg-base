from langchain_openai import ChatOpenAI            # LangChain 封装的 OpenAI 兼容聊天模型客户端
from langchain_core.prompts import ChatPromptTemplate    # 提示词模板工具，支持变量占位符
from app.config import settings                     # 导入配置
from app.db.vector_store import get_vector_store    # 导入向量数据库操作

def get_llm(streaming: bool = False):
    """
    创建一个大语言模型（LLM）实例。
    streaming=True 时开启流式输出，可以逐字返回结果（打字机效果）。
    """
    return ChatOpenAI(
        model=settings.CHAT_MODEL,                  # 使用的模型，如 "glm-4-flash"
        openai_api_key=settings.OPENAI_API_KEY,     # API 密钥
        openai_api_base=settings.OPENAI_BASE_URL,   # API 地址（智谱）
        temperature=0.7,                            # 温度参数：0=确定性回答，1=更有创意，0.7 是平衡值
        streaming=streaming,                        # 是否开启流式输出
    )

# ========== RAG 提示词模板 ==========
# 这是发送给 LLM 的「指令 + 上下文 + 问题」的模板
# {context}、{chat_history}、{question} 是占位符，调用时会被实际内容替换
RAG_PROMPT = ChatPromptTemplate.from_template("""
你是一个专业的知识库助手。请根据以下检索到的上下文信息来回答用户的问题。
如果上下文中没有相关信息，请诚实地说"我在知识库中没有找到相关信息"，不要编造答案。
回答时请引用信息来源。

## 检索到的上下文
{context}

## 对话历史
{chat_history}

## 用户问题
{question}

请用中文回答：
""")

async def retrieve_and_answer(question: str, chat_history: str = "", collection: str = "default"):
    """
    RAG 核心流程（非流式版本）：
    用户提问 → 语义检索相关文档 → 把文档 + 问题一起发给 LLM → 返回完整回答
    """
    # ====== 第 1 步：语义检索 ======
    # 把用户的问题转成向量，在向量数据库中找到最相似的文档片段
    vector_store = get_vector_store(collection)       # 获取向量数据库实例
    retriever = vector_store.as_retriever(
        search_kwargs={"k": settings.TOP_K}           # 返回 Top K（默认 4）个最相关的结果
    )
    relevant_docs = retriever.invoke(question)        # 执行检索，返回相关文档列表
    
    # ====== 第 2 步：拼接上下文 ======
    # 把检索到的多个文档片段合并成一段文字，附上来源信息
    context = "\n\n".join([
        f"[来源: {doc.metadata.get('source', '未知')}]\n{doc.page_content}"
        for doc in relevant_docs  # 列表推导式：遍历每个文档，格式化为 "[来源: xxx] 内容"
    ])
    
    # ====== 第 3 步：调用 LLM 生成回答 ======
    llm = get_llm()                    # 创建 LLM 实例（非流式）
    chain = RAG_PROMPT | llm           # 用 | 管道符把提示词模板和 LLM 串联成一个链
    response = chain.invoke({          # 填充模板变量并调用 LLM
        "context": context,            # 检索到的参考资料
        "chat_history": chat_history,  # 之前的对话记录
        "question": question,          # 用户当前的问题
    })
    
    # ====== 第 4 步：整理返回结果 ======
    # 用 set() 去重，避免同一个文件出现多次
    sources = list(set(
        doc.metadata.get("source", "未知") for doc in relevant_docs
    ))
    
    return {
        "answer": response.content,    # LLM 生成的回答文本
        "sources": sources,            # 引用的文件来源列表
    }

async def retrieve_and_stream(question: str, chat_history: str = "", collection: str = "default"):
    """
    RAG 流式版本：逐 token（逐字）返回 LLM 的回答。
    使用 yield 关键字，这是一个「异步生成器」函数，
    调用方可以用 async for 逐个获取生成的文字片段。
    """
    # 检索过程与非流式版本相同
    vector_store = get_vector_store(collection)
    retriever = vector_store.as_retriever(
        search_kwargs={"k": settings.TOP_K}
    )
    relevant_docs = retriever.invoke(question)
    
    context = "\n\n".join([
        f"[来源: {doc.metadata.get('source', '未知')}]\n{doc.page_content}"
        for doc in relevant_docs
    ])
    
    llm = get_llm(streaming=True)   # 注意这里 streaming=True，开启流式
    chain = RAG_PROMPT | llm
    
    # astream() 是异步流式调用，LLM 每生成一小段文字就会立即返回
    async for chunk in chain.astream({
        "context": context,
        "chat_history": chat_history,
        "question": question,
    }):
        if chunk.content:             # 如果这个片段有内容（排除空片段）
            yield chunk.content       # yield 逐个发送给调用方（前端会实时显示）