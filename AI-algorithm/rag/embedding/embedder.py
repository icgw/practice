# -*- coding: utf-8 -*-
"""本地 bge 向量化，最简实现。"""

from typing import List
from sentence_transformers import SentenceTransformer

from ..config import EMBEDDING_MODEL

class LocalEmbedder:
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model = SentenceTransformer(model_name)
        # 手动加载 Transformer 和 Pooling，显式指定维度，绕过 modules.json
        # word_embedding_model = models.Transformer(model_name)
        
        # pooling_model = models.Pooling(
        #     word_embedding_model.get_word_embedding_dimension(),  # 会自动获取到 768
        #     pooling_mode="cls"  # BGE 系列通常用 cls pooling
        # )
        
        # self.model = SentenceTransformer(modules=[word_embedding_model, pooling_model])
        

    def embed_chunks(self, texts: List[str]) -> List[List[float]]:
        vecs = self.model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return vecs.tolist()

    def embed_query(self, text: str) -> List[float]:
        # BGE 查询端建议加指令
        instruction = "为这个句子生成表示以用于检索相关文章："
        vec = self.model.encode(
            [instruction + text],
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        return vec[0].tolist()