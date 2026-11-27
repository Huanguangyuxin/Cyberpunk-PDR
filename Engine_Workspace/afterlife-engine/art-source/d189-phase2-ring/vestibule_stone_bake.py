"""Bake the three physically separate sandstone finish maps used by the entrance triptych."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).parent / "vestibule-stone"
W, H = 2048, 1024
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, y / H
rng = np.random.default_rng(188247)


def noise(xpos, ypos, cols, rows):
    samples = rng.uniform(-1, 1, (rows + 1, cols + 1)).astype('f')
    fx, fy = (xpos % 1) * cols, (ypos % 1) * rows
    ix, iy = np.minimum(fx.astype(int), cols - 1), np.minimum(fy.astype(int), rows - 1)
    ax, ay = fx-ix, fy-iy
    ax, ay = ax*ax*(3-2*ax), ay*ay*(3-2*ay)
    top = samples[iy, ix]*(1-ax) + samples[iy, ix+1]*ax
    bottom = samples[iy+1, ix]*(1-ax) + samples[iy+1, ix+1]*ax
    return top*(1-ay)+bottom*ay


def write(name, values):
    Image.fromarray(np.uint8(np.clip(values, 0, 255))).save(OUT / (name + ".png"), optimize=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    # Parallel depositional beds curve together through two broad, local deformations.
    warp = .047*noise(u, v, 4, 3) + .014*noise(u, v, 10, 7)
    bedding = .34 + v*.47 + (u-.50)*.12 + .040*np.sin(np.pi*(u*2.7+v*.35)) + warp
    beds = .52*noise(u*.47, bedding, 7, 77) + .28*noise(u*.61, bedding, 10, 213)
    laminae = noise(u*.82, bedding, 15, 445)
    clay = np.clip((.18 - np.abs(laminae-.30))*4., 0, 1)
    pebble = noise(u, v, 139, 76)
    fine = rng.normal(0, 1, (H, W)).astype('f')
    pores = np.maximum(0, noise(u*.88, v*.89, 690, 362) - .54)
    calcite = np.clip((noise(u, bedding, 11, 134)-.43)*2, 0, 1)
    base = 1 + .24*beds + .036*laminae - .035*clay + .023*pebble + .014*fine - .16*pores
    color = base[:,:,None]*np.array([147,128,106]) + calcite[:,:,None]*np.array([17,16,14])
    height = .0020*beds + .00055*laminae - .00020*clay + .00014*pebble + .000029*fine - .00084*pores
    # Image rows descend, while the exported UV v coordinate rises.
    sy, sx = np.gradient(height, 1.90/H, 4.47/W)
    normals = np.dstack((-sx, sy, np.ones_like(sx)))
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    rough = np.clip(.63-.078*calcite+.035*pebble+.21*pores+.030*clay, .48, .89)
    write('bedding-albedo', color)
    write('cut-normal', (normals*.5+.5)*255)
    write('pores-roughness', np.dstack((np.ones_like(rough),rough, np.zeros_like(rough)))*255)
