from langchain_text_splitters import RecursiveCharacterTextSplitter  # 新版 LangChain 将文本切分器拆分到独立包
from langchain_community.document_loaders import (
    PyPDFLoader,                  # PDF 文件加载器
    TextLoader,                   # 纯文本文件加载器
    UnstructuredMarkdownLoader,   # Markdown 文件加载器
)
from app.config import settings   # 导入配置
import tempfile                   # Python 内置模块，用于创建临时文件
import os                         # Python 内置模块，用于文件操作（如删除文件）

def load_document(file_path: str, file_type: str):
    """
    根据文件后缀名选择合适的加载器来读取文档内容。
    返回值是一个 Document 对象列表，每个对象包含 page_content（文本）和 metadata（元数据）。
    """
    if file_type == "pdf":
        loader = PyPDFLoader(file_path)                          # PDF → 按页解析文本
    elif file_type == "md":
        loader = UnstructuredMarkdownLoader(file_path)            # Markdown → 解析为纯文本
    else:
        loader = TextLoader(file_path, encoding="utf-8")         # 其他 → 当作纯文本读取
    return loader.load()  # .load() 执行实际的文件读取，返回 Document 列表

def split_documents(documents):
    """
    将长文档切分成小块（chunk）。
    为什么要切分？因为 LLM 的上下文窗口有限，而且小块文本检索更精准。
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,         # 每块最大 500 字符
        chunk_overlap=settings.CHUNK_OVERLAP,   # 相邻块重叠 50 字符，避免关键信息被切断
        # 切分优先级：先按双换行（段落）切，切不动再按单换行，再按句号，最后按空格和字符
        separators=["\n\n", "\n", "。", ".", " ", ""],
    )
    return splitter.split_documents(documents)  # 返回切分后的 Document 列表

async def process_and_store(file_content: bytes, filename: str, collection: str = "default"):
    """
    完整的文档处理流程：接收上传的文件 → 解析 → 切分 → 存入向量数据库。
    这是一个 async 异步函数，用 await 调用，不会阻塞服务器处理其他请求。
    
    参数：
        file_content: 文件的二进制内容（bytes 类型）
        filename: 原始文件名，如 "笔记.pdf"
        collection: 知识库集合名称，默认 "default"
    """
    # 从文件名中提取后缀，如 "笔记.pdf" → "pdf"
    ext = filename.rsplit(".", 1)[-1].lower()  # rsplit 从右边分割，[-1] 取最后一部分
    
    # 将内存中的文件内容写入临时文件（因为文档加载器需要读取文件路径）
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp:
        tmp.write(file_content)   # 把二进制内容写入临时文件
        tmp_path = tmp.name       # 获取临时文件的路径

    try:
        # ====== 核心三步：加载 → 切分 → 存储 ======
        docs = load_document(tmp_path, ext)       # 第一步：读取文件内容为 Document 对象
        chunks = split_documents(docs)             # 第二步：将长文本切分为小块
        
        # 为每个文本块添加来源信息（metadata），方便后续告诉用户「答案来自哪个文件」
        for chunk in chunks:
            chunk.metadata["source"] = filename    # 记录原始文件名
        
        # 第三步：将文本块存入向量数据库（自动调用 Embedding 模型转换为向量）
        from app.db.vector_store import get_vector_store  # 延迟导入，避免循环依赖
        vector_store = get_vector_store(collection)
        vector_store.add_documents(chunks)         # 批量添加到向量数据库
        
        return {"filename": filename, "chunks": len(chunks)}  # 返回处理结果
    finally:
        os.unlink(tmp_path)  # 无论成功还是失败，都删除临时文件，避免磁盘垃圾
