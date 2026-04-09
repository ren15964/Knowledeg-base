import os                        # Python 内置模块，用于读取操作系统的环境变量
from dotenv import load_dotenv   # 从 .env 文件中加载环境变量到系统环境中

load_dotenv()  # 执行加载：读取项目根目录下的 .env 文件，把里面的键值对注入环境变量

class Settings:
    """配置类：集中管理所有配置项，方便其他模块统一引用"""
    
    # os.getenv("KEY", "默认值") → 从环境变量读取，如果没设置就用默认值
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")           # 智谱 API 密钥
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")  # API 请求地址
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "embedding-3")   # 文本向量化模型名称
    CHAT_MODEL: str = os.getenv("CHAT_MODEL", "glm-4-flash")             # 对话用的大语言模型名称
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")  # 向量数据库的本地存储路径
    CHUNK_SIZE: int = 500        # 文档切分时，每个文本块最多包含 500 个字符
    CHUNK_OVERLAP: int = 50      # 相邻文本块之间重叠 50 个字符，防止语义被截断
    TOP_K: int = 4               # 语义检索时，返回最相关的 4 个文档片段

# 创建一个全局配置实例，其他文件通过 from app.config import settings 来使用
settings = Settings()