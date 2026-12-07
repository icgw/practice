# -*- coding: utf-8 -*-
"""
chunking/chunker.py

基于句子边界的递归切分实现。
"""

import os
from typing import List, Dict, Union, Optional

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

from .base import (
    BaseChunker,
    clean_text,
    split_into_sentences,
    hard_split,
)


# ===========================================================================
# 将网页内容转换成 Markdown 格式的文本文件
# ===========================================================================
def url_to_md(url, output_file='output.md'):
    headers = {'User-Agent': 'Mozilla/5.0 ...'}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.encoding = resp.apparent_encoding
    
    soup = BeautifulSoup(resp.text, 'html.parser')
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    
    markdown = md(str(soup), heading_style='ATX')  # ATX 用 #，SETEXT 用 ===

    parent = os.path.dirname(os.path.abspath(output_file))
    os.makedirs(parent, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(markdown)
    print(f'已保存到 {output_file}')


# ===========================================================================
# 文件读取
# ===========================================================================

def load_document(file_path: str) -> str:
    """
    读取 txt / md 文档，返回纯文本字符串。
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    if ext not in (".txt", ".md", ".markdown"):
        raise ValueError(f"不支持的文件类型: {ext}，仅支持 .txt / .md")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()



# ===========================================================================
# 具体切分器
# ===========================================================================

class SentenceChunker(BaseChunker):
    """
    按句子边界切分，累加到 chunk_size 上限，支持 overlap。

    策略:
        1. 清洗文本 → 拆句；
        2. 超长句子用滑动窗口硬切；
        3. 句子依次累加，超限则截断并保留 overlap 尾巴。
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        if chunk_size <= 0:
            raise ValueError("chunk_size 必须为正整数")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap 需满足 0 <= overlap < chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(
        self,
        text: str,
        source: str = "unknown",
    ) -> List[Dict[str, Union[str, int]]]:
        text = clean_text(text)
        if not text:
            return []

        # 1. 拆句，超长句子硬切
        pieces: List[str] = []
        for sent in split_into_sentences(text):
            sent = sent.strip()
            if not sent:
                continue
            if len(sent) <= self.chunk_size:
                pieces.append(sent)
            else:
                pieces.extend(
                    hard_split(sent, self.chunk_size, self.chunk_overlap)
                )

        # 2. 累加合并为 chunk
        chunks: List[str] = []
        buf = ""
        for piece in pieces:
            if not buf:
                buf = piece
                continue
            if len(buf) + 1 + len(piece) <= self.chunk_size:
                buf += " " + piece
            else:
                chunks.append(buf)
                if self.chunk_overlap > 0:
                    tail = buf[-self.chunk_overlap:]
                    buf = tail + " " + piece
                    if len(buf) > self.chunk_size:
                        buf = piece
                else:
                    buf = piece
        if buf:
            chunks.append(buf)

        # 3. 组装输出（附带起始位置）
        result: List[Dict[str, Union[str, int]]] = []
        cursor = 0
        for idx, c in enumerate(chunks):
            c = c.strip()
            if not c:
                continue
            start = text.find(c[:30], cursor)
            if start == -1:
                start = cursor
            result.append({
                "content": c,
                "source": source,
                "chunk_id": idx,
                "start_char": start,
            })
            cursor = start + len(c)

        return result


# ===========================================================================
# 文件级便捷入口
# ===========================================================================

def chunk_document(
    file_path: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    chunker: Optional[BaseChunker] = None,
) -> List[Dict[str, Union[str, int]]]:
    """
    读取文件并切分。

    :param file_path:     txt / md 文件路径
    :param chunk_size:    chunk 字符上限（chunker 为 None 时生效）
    :param chunk_overlap: 相邻 chunk 重叠字符数
    :param chunker:       可选，自定义 BaseChunker 实例；传入时忽略上面两个参数
    """
    if not os.path.isfile(file_path):
        url_to_md('https://icgw.github.io/posts/talk-about-ai-algorithm-rag/', output_file = file_path)
    text = load_document(file_path)
    if chunker is None:
        chunker = SentenceChunker(chunk_size, chunk_overlap)
    return chunker.chunk_text(text, source=os.path.basename(file_path))