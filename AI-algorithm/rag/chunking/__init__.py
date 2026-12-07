# -*- coding: utf-8 -*-
"""Chunking 子包：对外暴露抽象基类、具体切分器与文件入口。"""

from .base import BaseChunker, clean_text, split_into_sentences
from .chunker import SentenceChunker, load_document, chunk_document

__all__ = [
    # 抽象 & 工具
    "BaseChunker",
    "clean_text",
    "split_into_sentences",
    # 具体实现
    "SentenceChunker",
    "load_document",
    "chunk_document",
]