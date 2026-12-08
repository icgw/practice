from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class DataConfig:
    root: str = "../data"
    batch_size: int = 64
    num_workers: int = 2
    pin_memory: bool = True


@dataclass
class ModelConfig:
    num_classes: int = 10
    dropout: float = 0.5


@dataclass
class TrainConfig:
    epochs: int = 5
    lr: float = 0.001
    weight_decay: float = 0.0
    device: str = "auto"
    output_dir: str = "./outputs"
    checkpoint_name: str = "mnist_cnn.pth"


@dataclass
class Config:
    seed: int = 42
    data: DataConfig = field(default_factory=DataConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    train: TrainConfig = field(default_factory=TrainConfig)


def _merge(dc: Any, values: dict[str, Any]) -> Any:
    """用 dict 覆盖 dataclass 字段（浅层，按子 dataclass 递归）。"""
    for key, value in values.items():
        if not hasattr(dc, key):
            raise KeyError(f"Unknown config key: {key}")
        current = getattr(dc, key)
        if hasattr(current, "__dataclass_fields__") and isinstance(value, dict):
            _merge(current, value)
        else:
            setattr(dc, key, value)
    return dc


def load_config(path: str | Path | None = None) -> Config:
    cfg = Config()
    if path is None:
        return cfg
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        values = yaml.safe_load(f) or {}
    return _merge(cfg, values)