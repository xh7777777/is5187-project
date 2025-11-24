"""Add Gaussian noise to images and denoise them with BM3D.

Usage examples:
    python bm3d_pipeline.py --input-dir set12 --output-dir outputs --noise-sigma 25
    python bm3d_pipeline.py --input-dir Set68 --output-dir outputs --noise-levels 15 25 50

When multiple noise levels are provided, outputs are organized under
<output>/sigmaXX/noisy and <output>/sigmaXX/bm3d with per-level metrics.csv
and a summary.csv aggregating averages.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

import numpy as np
from bm3d import bm3d, bm3d_rgb
from skimage import io, img_as_float32, img_as_ubyte
from skimage.metrics import peak_signal_noise_ratio, structural_similarity


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("dataset"),
        help="Folder containing clean images to be noised and denoised.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Where to save noisy, denoised images and metrics.csv.",
    )
    parser.add_argument(
        "--noise-sigma",
        type=float,
        default=25.0,
        help="Gaussian noise sigma (0-255 range) used to corrupt the clean images.",
    )
    parser.add_argument(
        "--noise-levels",
        type=float,
        nargs="+",
        help="Optional list of sigmas (0-255) to run; overrides --noise-sigma if set.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="Random seed for reproducible noise.",
    )
    return parser.parse_args()


def add_gaussian_noise(image: np.ndarray, sigma: float, rng: np.random.Generator) -> np.ndarray:
    """Add AWGN with sigma (0-255 scale) and clip to [0, 1]."""

    sigma_norm = sigma / 255.0
    noise = rng.normal(loc=0.0, scale=sigma_norm, size=image.shape)
    noisy = image + noise
    return np.clip(noisy, 0.0, 1.0)


def run_bm3d(noisy: np.ndarray, sigma: float) -> np.ndarray:
    """Apply BM3D (color-aware if needed)."""

    sigma_norm = sigma / 255.0
    if noisy.ndim == 3 and noisy.shape[2] in (3, 4):
        # Drop alpha if present; BM3D expects 3 channels.
        if noisy.shape[2] == 4:
            noisy = noisy[..., :3]
        denoised = bm3d_rgb(noisy, sigma_psd=sigma_norm)
    else:
        denoised = bm3d(noisy, sigma_psd=sigma_norm)
    return np.clip(denoised, 0.0, 1.0)


def compute_metrics(clean: np.ndarray, denoised: np.ndarray) -> Tuple[float, float]:
    channel_axis = -1 if clean.ndim == 3 else None
    psnr = peak_signal_noise_ratio(clean, denoised, data_range=1.0)
    ssim = structural_similarity(clean, denoised, data_range=1.0, channel_axis=channel_axis)
    return psnr, ssim


def save_image(image: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    io.imsave(path, img_as_ubyte(image))


def iter_images(folder: Path) -> Iterable[Path]:
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.tif", "*.tiff"):
        yield from folder.glob(ext)


def sigma_dir_name(sigma: float) -> str:
    text = f"{sigma}".rstrip("0").rstrip(".")
    return f"sigma{text}"


def run_single_sigma(
    files: Sequence[Path],
    output_root: Path,
    sigma: float,
    seed: int,
) -> Tuple[float, float, Path]:
    sigma_dir = output_root / sigma_dir_name(sigma)
    noisy_dir = sigma_dir / "noisy"
    denoised_dir = sigma_dir / "bm3d"
    rng = np.random.default_rng(seed)

    results = []
    for img_path in files:
        clean = img_as_float32(io.imread(img_path))
        noisy = add_gaussian_noise(clean, sigma=sigma, rng=rng)
        denoised = run_bm3d(noisy, sigma=sigma)

        psnr, ssim = compute_metrics(clean, denoised)
        results.append((img_path.name, psnr, ssim))

        save_image(noisy, noisy_dir / img_path.name)
        save_image(denoised, denoised_dir / img_path.name)

        print(f"{img_path.name} (sigma={sigma}): PSNR={psnr:.2f}dB SSIM={ssim:.4f}")

    metrics_path = sigma_dir / "metrics.csv"
    with metrics_path.open("w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["filename", "psnr", "ssim"])
        writer.writerows(results)
        psnr_avg = float(np.mean([r[1] for r in results]))
        ssim_avg = float(np.mean([r[2] for r in results]))
        writer.writerow(["AVG", f"{psnr_avg:.3f}", f"{ssim_avg:.4f}"])

    print(
        f"\nSaved noisy images to: {noisy_dir}\n"
        f"Saved BM3D outputs to: {denoised_dir}\n"
        f"Metrics saved to: {metrics_path}\n"
    )
    return psnr_avg, ssim_avg, metrics_path


def write_summary(
    summary: List[Tuple[float, float, float]], summary_path: Path, dataset_name: str
) -> None:
    with summary_path.open("w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["dataset", "noise_sigma", "avg_psnr", "avg_ssim"])
        for sigma, psnr_avg, ssim_avg in summary:
            writer.writerow([dataset_name, sigma, f"{psnr_avg:.3f}", f"{ssim_avg:.4f}"])


def main() -> None:
    args = parse_args()

    input_dir: Path = args.input_dir
    output_dir: Path = args.output_dir

    if not input_dir.exists():
        raise SystemExit(f"Input directory not found: {input_dir}")

    files = sorted(iter_images(input_dir))
    if not files:
        raise SystemExit(f"No images found in {input_dir}")

    noise_levels: List[float]
    if args.noise_levels:
        noise_levels = list(args.noise_levels)
    else:
        noise_levels = [args.noise_sigma]

    summary: List[Tuple[float, float, float]] = []
    for sigma in noise_levels:
        psnr_avg, ssim_avg, _ = run_single_sigma(
            files=files,
            output_root=output_dir,
            sigma=sigma,
            seed=args.seed,
        )
        summary.append((sigma, psnr_avg, ssim_avg))

    if len(summary) > 1:
        summary_path = output_dir / "summary.csv"
        write_summary(summary, summary_path=summary_path, dataset_name=input_dir.name)
        print(f"Summary saved to: {summary_path}")


if __name__ == "__main__":
    main()
