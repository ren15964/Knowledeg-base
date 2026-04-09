from langchain_openai import OpenAIEmbeddings          # LangChain 封装的 OpenAI 兼容 Embedding 客户端
from langchain_community.vectorstores import Chroma     # LangChain 封装的 ChromaDB 向量数据库客户端
from app.config import settings                         # 导入我们自己写的配置

# ========== 初始化 Embedding 模型 ==========
# Embedding 模型的作用：把一段文字转换成一组数字（向量），方便计算文本之间的相似度
# 这里使用智谱的 embedding-3 模型，通过 OpenAI 兼容接口调用
embeddings = OpenAIEmbeddings(
    model=settings.EMBEDDING_MODEL,           # 模型名称，如 "embedding-3"
    openai_api_key=settings.OPENAI_API_KEY,   # API 密钥，用于身份验证
    openai_api_base=settings.OPENAI_BASE_URL, # API 地址，指向智谱而非 OpenAI
)

# ========== 获取向量数据库实例 ==========
def get_vector_store(collection_name: str = "default") -> Chroma:
    """
    获取（或创建）一个向量数据库集合。
    collection_name 类似于「文件夹」的概念，不同知识库可以用不同的集合名区分。
    如果本地已有该集合的数据，会自动加载；如果没有，会新建一个空集合。
    """
    return Chroma(
        collection_name=collection_name,              # 集合名称（类似数据库的表名）
        embedding_function=embeddings,                # 指定用哪个模型来生成向量
        persist_directory=settings.CHROMA_PERSIST_DIR, # 数据持久化存储的本地目录
    )