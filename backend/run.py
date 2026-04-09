# backend/run.py —— PyInstaller 打包专用入口
import sys
import os

# 确保 backend/ 目录在 Python 搜索路径中
if getattr(sys, 'frozen', False):
    # PyInstaller 打包环境
    BASE_DIR = sys._MEIPASS  # PyInstaller 解压临时目录
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

# 现在可以正常导入 app 包了
from app.main import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)