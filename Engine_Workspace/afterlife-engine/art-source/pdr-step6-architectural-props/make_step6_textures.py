"""Generate layered procedural PBR detail maps for Step 6 High-Poly Architectural & Bar Props:
  1. `S6_Brushed_Metal_Normal.png` (512x512 fine directional brushed metal + micro-grain normal map)
  2. `S6_Reeded_Glass_Normal.png`  (512x512 vertical architectural reeded privacy glass normal map)
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent / 'textures'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def save_normal_from_height(h: np.ndarray, strength: float, path: Path):
    gx = np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)
    gy = np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([(nx / norm * 0.5 + 0.5), (ny / norm * 0.5 + 0.5), (nz / norm * 0.5 + 0.5)], axis=-1)
    Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(path)


rng = np.random.default_rng(20261203)
W = H = 512

# 1. Fine anisotropic brushed metal heightfield (tileable)
noise = rng.normal(0.0, 1.0, (H, W)).astype(np.float32)
# Streak horizontally via FFT band-pass so wraparound is 100% seamless
freq_y = np.fft.fftfreq(H)[:, None]
freq_x = np.fft.fftfreq(W)[None, :]
filt = np.exp(-((freq_x * 18.0) ** 2)) * np.exp(-((np.abs(freq_y) - 0.18) ** 2) / 0.04)
brushed = np.fft.ifft2(np.fft.fft2(noise) * filt).real
brushed = (brushed - brushed.min()) / max(1e-6, brushed.max() - brushed.min())
save_normal_from_height(brushed, 2.2, OUT_DIR / 'S6_Brushed_Metal_Normal.png')

# 2. Architectural vertical reeded glass heightfield (32 flutes across tile)
u = np.linspace(0.0, 1.0, W, endpoint=False)[None, :]
v = np.linspace(0.0, 1.0, H, endpoint=False)[:, None]
flute_phase = (u * 32.0) % 1.0
reed = np.sqrt(np.maximum(0.0, 1.0 - (2.0 * flute_phase - 1.0) ** 2))
ripple = 0.03 * np.sin(v * 2.0 * np.pi * 3.0) * np.cos(u * 2.0 * np.pi * 8.0)
save_normal_from_height(reed + ripple, 3.6, OUT_DIR / 'S6_Reeded_Glass_Normal.png')

print('Generated Step 6 PBR normal maps in', OUT_DIR)
