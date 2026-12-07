# -*- coding: utf-8 -*-
"""端到端流水线：建索引 + 查询。"""

import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from .chunking import chunk_document
from .embedding.embedder import LocalEmbedder
from .store.vector_store import SimpleVectorStore
from .generation.ollama_llm import generate
from .config import TOP_K


class RAGPipeline:
    def __init__(self):
        self.embedder = LocalEmbedder()
        self.store = SimpleVectorStore()

    def build_index(self, file_path: str):
        """读取文档 → 切分 → 向量化 → 入库。"""
        chunks = chunk_document(file_path)
        if not chunks:
            print("文档为空，未建立索引")
            return
        texts = [c["content"] for c in chunks]
        vectors = self.embedder.embed_chunks(texts)
        self.store.add(vectors, chunks)
        print(f"索引建立完成：{len(chunks)} 个 chunk")

    def query(self, question: str, top_k: int = TOP_K) -> str:
        """检索 + 生成。"""
        q_vec = self.embedder.embed_query(question)
        hits = self.store.search(q_vec, top_k=top_k)
        if not hits:
            return "知识库为空，请先调用 build_index()"
        return generate(question, hits)

# 便捷用法
if __name__ == "__main__":
    pipe = RAGPipeline()
    pipe.build_index("data/CUSTOM/raw/wahtisrag.md")
    ans = pipe.query("请回答：什么是RAG？")
    print(ans)