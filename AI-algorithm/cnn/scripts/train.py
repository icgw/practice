from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torch.nn as nn
from tqdm import tqdm

from ..config import load_config
from ..data import build_dataloaders
from ..engine import evaluate, train_epoch
from ..model import SimpleCNN
from ..utils import ensure_dir, resolve_device, set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a CNN on MNIST")
    parser.add_argument(
        "--config", type=str, default=None, help="Path to YAML config"
    )
    # 常用超参可覆盖配置文件
    parser.add_argument("--epochs", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--lr", type=float, default=None)
    parser.add_argument("--device", type=str, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)

    # CLI 覆盖
    if args.epochs is not None:
        cfg.train.epochs = args.epochs
    if args.batch_size is not None:
        cfg.data.batch_size = args.batch_size
    if args.lr is not None:
        cfg.train.lr = args.lr
    if args.device is not None:
        cfg.train.device = args.device

    set_seed(cfg.seed)
    device = resolve_device(cfg.train.device)
    out_dir = ensure_dir(cfg.train.output_dir)
    print(f"Using device: {device}")

    loaders = build_dataloaders(cfg.data)
    model = SimpleCNN(
        num_classes=cfg.model.num_classes, dropout=cfg.model.dropout
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=cfg.train.lr,
        weight_decay=cfg.train.weight_decay,
    )

    best_acc = 0.0
    ckpt_path = out_dir / cfg.train.checkpoint_name

    for epoch in tqdm(range(1, cfg.train.epochs + 1), desc="Epochs"):
        train_m = train_epoch(model, loaders.train, criterion, optimizer, device)
        test_m = evaluate(model, loaders.test, criterion, device)

        print(
            f"Epoch {epoch:02d} | "
            f"Train Loss: {train_m.loss:.4f}, Train Acc: {train_m.acc * 100:.2f}% | "
            f"Test Loss: {test_m.loss:.4f}, Test Acc: {test_m.acc * 100:.2f}%"
        )

        if test_m.acc > best_acc:
            best_acc = test_m.acc
            torch.save(model.state_dict(), ckpt_path)

    print(f"Best Test Acc: {best_acc * 100:.2f}% | Checkpoint: {ckpt_path}")


if __name__ == "__main__":
    main()