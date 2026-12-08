import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import torch
import torchvision
from torchvision import transforms

from cnn.model import SimpleCNN
from cnn.data import MNIST_MEAN, MNIST_STD
from cnn.utils import resolve_device


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ckpt", default="./outputs/mnist_cnn.pth")
    parser.add_argument("--num", type=int, default=8)
    parser.add_argument("--device", default="auto")
    args = parser.parse_args()

    device = resolve_device(args.device)

    # 数据
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(MNIST_MEAN, MNIST_STD),
    ])
    dataset = torchvision.datasets.MNIST(
        root="./data", train=False, download=True, transform=transform
    )

    # 模型
    model = SimpleCNN().to(device)
    model.load_state_dict(torch.load(Path(args.ckpt), map_location=device))
    model.eval()

    # 逐个展示
    for i in range(args.num):
        img, true_label = dataset[i]

        with torch.no_grad():
            pred = model(img.unsqueeze(0).to(device)).argmax(dim=1).item()

        # 反归一化才能正常显示
        img_show = img * torch.tensor(MNIST_STD).view(1, 1, 1) + \
                   torch.tensor(MNIST_MEAN).view(1, 1, 1)
        img_show = img_show.clamp(0, 1).squeeze(0).numpy()

        print(f"[{i}] 真实: {true_label}  预测: {pred}  {'✓' if pred == true_label else '✗'}")

        plt.imshow(img_show, cmap="gray")
        plt.title(f"pred={pred} / true={true_label}",
                  color="green" if pred == true_label else "red")
        plt.axis("off")
        plt.show()   # 关掉窗口后自动进入下一张


if __name__ == "__main__":
    main()