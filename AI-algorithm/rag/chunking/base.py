# -*- coding: utf-8 -*-
"""
chunking/base.py

切分模块的抽象基类与通用工具函数。
- BaseChunker: 所有切分策略的统一接口
- 工具函数: 文本清洗、句子拆分、超长片段硬切
"""

import re
from abc import ABC, abstractmethod
from typing import List, Dict, Union


# ===========================================================================
# 通用工具函数
# ===========================================================================

def clean_text(text: str) -> str:
    """
    基础文本清洗：
    - 统一换行符
    - 折叠行内多余空白（保留段落结构）
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_sentences(text: str) -> List[str]:
    """
    按句子边界拆分，中英文兼容。
    """
    # 保护常见缩写
    text = (text.replace("Mr.", "Mr<DOT>")
                .replace("Dr.", "Dr<DOT>")
                .replace("e.g.", "e<DOT>g<DOT>")
                .replace("i.e.", "i<DOT>e<DOT>"))

    # 中英文句末符号后切分
    pattern = r"(?<=[。！？!?])\s*|(?<=[.!?])\s+"
    sentences = re.split(pattern, text)

    return [s.replace("<DOT>", ".") for s in sentences if s and s.strip()]


def hard_split(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """
    超长片段按字符窗口滑动硬切。
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size 必须为正整数")
    step = max(1, chunk_size - chunk_overlap)
    return [text[i:i + chunk_size] for i in range(0, len(text), step)]


# ===========================================================================
# 抽象基类
# ===========================================================================

class BaseChunker(ABC):
    """
    所有切分策略的统一接口。

    子类必须实现 chunk_text()，输入纯文本、输出 chunk 列表。
    每个 chunk 统一为 dict，至少包含:
        content   : str  切分后的文本
        source    : str  来源标识
        chunk_id  : int  序号（从 0 开始）
        start_char: int  在原文中的起始字符位置
    """

    @abstractmethod
    def chunk_text(
        self,
        text: str,
        source: str = "unknown",
    ) -> List[Dict[str, Union[str, int]]]:
        """将纯文本切分为 chunk 列表。"""
        raise NotImplementedError

    def __call__(self, text: str, source: str = "unknown"):
        return self.chunk_text(text, source=source)