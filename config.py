"""配置管理：从 .env 文件读取小米大模型 API 的密钥和地址。"""

import os
from dotenv import load_dotenv

# 自动加载项目根目录下的 .env 文件
load_dotenv()

# 小米大模型 API Key
MILM_API_KEY = os.getenv("MILM_API_KEY", "")

# 小米大模型 API 地址（OpenAI 兼容格式，如 https://xxx/v1）
MILM_API_BASE_URL = os.getenv("MILM_API_BASE_URL", "")

# 使用的模型名称
MILM_MODEL_NAME = os.getenv("MILM_MODEL_NAME", "MiLM-6B")


def check_config():
    """检查配置是否完整，缺失时提示用户。"""
    missing = []
    if not MILM_API_KEY:
        missing.append("MILM_API_KEY")
    if not MILM_API_BASE_URL:
        missing.append("MILM_API_BASE_URL")
    if missing:
        print(f"[错误] 缺少配置: {', '.join(missing)}")
        print("请在项目根目录创建 .env 文件，格式如下：")
        print('MILM_API_KEY=你的API_KEY')
        print('MILM_API_BASE_URL=https://你的API地址/v1')
        return False
    return True
