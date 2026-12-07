# -*- coding: utf-8 -*-
"""极简内存向量库，余弦相似度检索。"""

import numpy as np
from typing import List, Dict, Any


class SimpleVectorStore:
    def __init__(self):
        self.vectors: List[List[float]] = []
        self.documents: List[Dict[str, Any]] = []

    def add(self, vectors: List[List[float]], documents: List[Dict[str, Any]]):
        self.vectors.extend(vectors)
        self.documents.extend(documents)

    def search(self, query_vec: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        if not self.vectors:
            return []
        q = np.array(query_vec)
        mat = np.array(self.vectors)
        scores = mat @ q  # 已归一化，内积即余弦相似度
        idxs = np.argsort(scores)[::-1][:top_k]
        return [
            {"score": float(scores[i]), **self.documents[i]}
            for i in idxs
        ]