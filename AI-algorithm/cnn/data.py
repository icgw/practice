from __future__ import annotations

from dataclasses import dataclass

from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from .config import DataConfig

# MNIST 官方统计量，作为常量便于复用/修改
MNIST_MEAN = (0.1307,)
MNIST_STD = (0.3081,)


@dataclass
class DataLoaders:
    train: DataLoader
    test: DataLoader


def build_transform() -> transforms.Compose:
    return transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(MNIST_MEAN, MNIST_STD),
        ]
    )


def build_dataloaders(cfg: DataConfig) -> DataLoaders:
    transform = build_transform()

    train_dataset = datasets.MNIST(
        root=cfg.root, train=True, download=True, transform=transform
    )
    test_dataset = datasets.MNIST(
        root=cfg.root, train=False, download=True, transform=transform
    )

    common = dict(
        batch_size=cfg.batch_size,
        num_workers=cfg.num_workers,
        pin_memory=cfg.pin_memory,
    )

    train_loader = DataLoader(train_dataset, shuffle=True, **common)
    test_loader = DataLoader(test_dataset, shuffle=False, **common)
    return DataLoaders(train=train_loader, test=test_loader)