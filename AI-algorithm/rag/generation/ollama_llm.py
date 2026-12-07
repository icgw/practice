# -*- coding: utf-8 -*-
"""调用本地 Ollama 生成回答。"""

import requests
from typing import List, Dict
from ..config import OLLAMA_BASE_URL, OLLAMA_MODEL


def generate(query: str, contexts: List[Dict]) -> str:
    context_text = "\n\n".join(
        f"[{i+1}] {c['content']}" for i, c in enumerate(contexts)
    )

    prompt = f"""你是一个严谨的问答助手。请仅基于以下知识库内容回答用户问题。
如果知识库中没有相关信息，直接回答“根据已有资料无法回答该问题”。

知识库内容：
{context_text}

用户问题：{query}

回答："""
    payload = {
    "model": OLLAMA_MODEL,
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
    }
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"]