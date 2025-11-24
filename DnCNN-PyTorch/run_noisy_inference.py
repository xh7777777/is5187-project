"""Denoise a folder of pre-noised images with a trained DnCNN model.

Usage example:
    python run_noisy_inference.py \
        --model-path logs/DnCNN-S-25/net.pth \
        --clean-dir data/Set12 \
        --noisy-dir data/noisy \
        --output-dir ../outputs_dncnn
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
import torch
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

from models import DnCNN


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DnCNN denoising on pre-noised data")
    parser.add_argument(
        "--model-path",
        type=Path,
        default=Path("logs/DnCNN-S-25/net.pth"),
        help="Path to trained DnCNN weights (state_dict).",
    )
    parser.add_argument(
        "--clean-dir",
        type=Path,
        default=Path("data/Set12"),
        help="Directory containing clean reference images (filenames must match noisy inputs).",
    )
    parser.add_argument(
        "--noisy-dir",
        type=Path,
        default=Path("data/noisy"),
        help="Directory containing noisy input images.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("../outputs_dncnn"),
        help="Where to save denoised images and metrics.csv.",
    )
    parser.add_argument(
        "--num-layers",
        type=int,
        default=17,
        help="Number of layers used by the model (17 for DnCNN-S).",
    )
    return parser.parse_args()


def load_gray(path: Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Failed to read image: {path}")
    return image.astype(np.float32) / 255.0


def save_gray(image: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(image * 255.0, 0, 255).astype(np.uint8)
    cv2.imwrite(str(path), clipped)


def denoise_single(model: torch.nn.Module, tensor: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return torch.clamp(tensor - model(tensor), 0.0, 1.0)


def compute_metrics(clean: np.ndarray, denoised: np.ndarray) -> Tuple[float, float]:
    psnr = peak_signal_noise_ratio(clean, denoised, data_range=1.0)
    ssim = structural_similarity(clean, denoised, data_range=1.0)
    return psnr, ssim


def main() -> None:
    args = parse_args()

    if not args.model_path.exists():
        raise SystemExit(f"Model not found: {args.model_path}")
    if not args.noisy_dir.exists():
        raise SystemExit(f"Noisy directory not found: {args.noisy_dir}")
    if not args.clean_dir.exists():
        raise SystemExit(f"Clean directory not found: {args.clean_dir}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    net = DnCNN(channels=1, num_of_layers=args.num_layers).to(device)
    state_dict = torch.load(args.model_path, map_location=device)
    if any(k.startswith("module.") for k in state_dict.keys()):
        state_dict = {k.replace("module.", "", 1): v for k, v in state_dict.items()}
    net.load_state_dict(state_dict)
    net.eval()

    noisy_files = sorted(args.noisy_dir.glob("*.png"))
    if not noisy_files:
        raise SystemExit(f"No noisy images found in {args.noisy_dir}")

    results: List[Tuple[str, float, float]] = []
    denoised_dir = args.output_dir / "denoised"

    for noisy_path in noisy_files:
        clean_path = args.clean_dir / noisy_path.name
        if not clean_path.exists():
            print(f"Skip {noisy_path.name}: clean image not found at {clean_path}")
            continue

        noisy = load_gray(noisy_path)
        clean = load_gray(clean_path)

        tensor = torch.from_numpy(noisy).unsqueeze(0).unsqueeze(0).to(device)
        denoised_tensor = denoise_single(net, tensor)
        denoised = denoised_tensor.squeeze().cpu().numpy()

        psnr, ssim = compute_metrics(clean, denoised)
        results.append((noisy_path.name, psnr, ssim))

        save_gray(denoised, denoised_dir / noisy_path.name)
        print(f"{noisy_path.name}: PSNR={psnr:.2f}dB SSIM={ssim:.4f}")

    if not results:
        raise SystemExit("No matching noisy/clean image pairs were processed.")

    metrics_path = args.output_dir / "metrics.csv"
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    with metrics_path.open("w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["filename", "psnr", "ssim"])
        for name, psnr, ssim in results:
            writer.writerow([name, f"{psnr:.6f}", f"{ssim:.6f}"])
        avg_psnr = float(np.mean([r[1] for r in results]))
        avg_ssim = float(np.mean([r[2] for r in results]))
        writer.writerow(["AVG", f"{avg_psnr:.3f}", f"{avg_ssim:.4f}"])

    print("\nDenoised images saved to:", denoised_dir)
    print("Metrics saved to:", metrics_path)


if __name__ == "__main__":
    main()
