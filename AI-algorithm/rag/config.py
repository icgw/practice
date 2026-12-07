# -*- coding: utf-8 -*-
"""全局配置，按需修改。"""

# 切分
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# 向量模型（你本地已可用的）
EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5"

# 检索
TOP_K = 3

# Ollama 本地服务
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5:7b"   # 先 ollama pull qwen2.5:7b