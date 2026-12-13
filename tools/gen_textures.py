#!/usr/bin/env python3
"""Genera le texture PBR procedurali di Ombre su Ashgrove (opera originale, nessun asset esterno).

Per ogni materiale produce, in game/assets/textures/:
  <nome>_albedo.jpg   colore (sRGB)
  <nome>_normal.jpg   normal map tangent space (convenzione OpenGL, come vuole three.js)
  <nome>_orm.jpg      R = occlusione, G = rugosita', B = metallicita'
Tutte le texture sono ripetibili (tileable). Requisiti: numpy, Pillow.
Uso:  python3 tools/gen_textures.py
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', 'game', 'assets', 'textures')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1977)


# ---------- rumore ripetibile ----------
def fractal(n, beta=2.0, lo=1.0, hi=None, seed=None):
    """Rumore frattale periodico: rumore bianco filtrato 1/f^beta nello spazio delle frequenze."""
    r = np.random.default_rng(seed) if seed is not None else rng
    w = r.standard_normal((n, n))
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    k = np.sqrt(fx ** 2 + fy ** 2)
    k[0, 0] = 1
    amp = 1.0 / k ** (beta / 2)
    amp[k < lo] = 0
    if hi:
        amp[k > hi] = 0
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * amp))
    out -= out.min()
    return out / (out.max() + 1e-9)


def blur(a, radius):
    """Sfocatura gaussiana periodica via FFT."""
    n0, n1 = a.shape
    fy = np.fft.fftfreq(n0)[:, None]
    fx = np.fft.fftfreq(n1)[None, :]
    g = np.exp(-2 * (np.pi * radius) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    # OpenGL: +Y verso l'alto dell'immagine (riga 0 = alto)
    nx, ny, nz = -dx, dy, np.ones_like(h)
    l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    n = np.stack([nx / l, ny / l, nz / l], -1)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def ao_from_height(h, radius=6, k=2.5):
    return np.clip(1 - np.maximum(blur(h, radius) - h, 0) * k, 0, 1)


def save(name, albedo, height, rough, metal=None, nstrength=8.0, ao=None, q=88):
    albedo = np.clip(albedo, 0, 1)
    Image.fromarray((albedo * 255).astype(np.uint8)).save(f'{OUT}/{name}_albedo.jpg', quality=q)
    Image.fromarray(normal_from_height(height, nstrength)).save(f'{OUT}/{name}_normal.jpg', quality=q)
    if ao is None:
        ao = ao_from_height(height)
    if metal is None:
        metal = np.zeros_like(rough)
    orm = np.stack([ao, np.clip(rough, 0, 1), metal], -1)
    Image.fromarray((orm * 255).astype(np.uint8)).save(f'{OUT}/{name}_orm.jpg', quality=q)
    print('ok', name)


def rgb(*c):
    return np.array(c, dtype=np.float32) / 255.0


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


N = 1024
yy, xx = np.mgrid[0:N, 0:N] / N

# ---------- asfalto bagnato con pozzanghere e crepe ----------
def asphalt():
    grit = fractal(N, 0.6, lo=120)
    mid = fractal(N, 2.2, lo=2)
    big = fractal(N, 2.6, lo=1, hi=8)
    stones = (fractal(N, 0.2, lo=200) > 0.72).astype(float) * fractal(N, 1.0, lo=60)
    crack_src = np.abs(fractal(N, 2.4, lo=3, hi=40) - 0.5)
    cracks = 1 - sstep(0.0, 0.012, crack_src)
    cracks *= sstep(0.55, 0.7, fractal(N, 2.5, lo=1, hi=6))
    puddle = sstep(0.7, 0.74, big * 0.7 + mid * 0.3)
    height = grit * 0.35 + stones * 0.4 + mid * 0.6 - cracks * 0.6
    height = height * (1 - puddle) + (height.mean() - 0.15) * puddle
    base = mix(rgb(38, 39, 42), rgb(62, 62, 64), grit * 0.6 + stones * 0.5)
    base = mix(base, rgb(28, 28, 30), sstep(0.4, 0.8, mid) * 0.6)  # rattoppi di catrame
    base = mix(base, rgb(16, 16, 17), cracks)
    wet = 0.6 + 0.4 * mid
    base = base * (1 - 0.45 * puddle[..., None]) * (0.85 + 0.15 * wet[..., None])
    rough = 0.55 + grit * 0.3 - mid * 0.15
    rough = rough * (1 - puddle) + 0.04 * puddle
    save('asphalt', base, height, rough, nstrength=6)


# ---------- marciapiede in lastre di cemento ----------
def concrete():
    slabs = 2  # lastre per lato
    u, v = (xx * slabs) % 1, (yy * slabs) % 1
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    joint = 1 - sstep(0.004, 0.012, edge)
    pores = fractal(N, 0.5, lo=150)
    stain = fractal(N, 2.3, lo=2)
    moss = sstep(0.0, 1.0, joint) * fractal(N, 1.5, lo=20)
    height = pores * 0.3 + fractal(N, 2.0, lo=4) * 0.4 - joint * 0.9
    base = mix(rgb(120, 118, 112), rgb(92, 90, 86), stain)
    base = base * (0.9 + 0.2 * pores[..., None])
    base = mix(base, rgb(40, 46, 34), moss * 0.7)
    base = mix(base, rgb(55, 54, 52), joint * 0.7)
    puddle = sstep(0.7, 0.75, fractal(N, 2.6, lo=1, hi=6))
    base *= (1 - 0.3 * puddle[..., None])
    rough = 0.8 - stain * 0.2 - puddle * 0.7
    save('concrete', base, height, rough, nstrength=5)


# ---------- mattoni neutri (tinti per edificio nel gioco) ----------
def brick():
    rows, cols = 48, 12  # mattoni per tile (tile = 3 m)
    v = yy * rows
    row = np.floor(v).astype(int)
    u = xx * cols + (row % 2) * 0.5
    col = np.floor(u).astype(int)
    fu, fv = u % 1, v % 1
    mortar = 1 - sstep(0.02, 0.06, np.minimum(np.minimum(fu, 1 - fu) * 0.25 * 4, np.minimum(fv, 1 - fv)))
    bid = (row * 131 + (col % cols) * 71) % 997
    tone = (np.sin(bid * 12.9898) * 43758.5453) % 1
    tone2 = (np.sin(bid * 78.233) * 12543.21) % 1
    chips = fractal(N, 1.2, lo=40)
    dirt = fractal(N, 2.2, lo=2)
    streak = blur(fractal(N, 1.0, lo=30), 2) * sstep(0.3, 1.0, yy)  # colature verso il basso
    height = (1 - mortar) * (0.7 + chips * 0.3) - (chips > 0.82) * 0.25
    base = mix(rgb(205, 190, 180), rgb(160, 140, 130), tone)
    base = base * (0.85 + 0.25 * tone2[..., None]) * (0.85 + 0.2 * chips[..., None])
    base = mix(base, rgb(150, 148, 140), mortar)
    base = base * (1 - 0.35 * dirt[..., None]) * (1 - 0.25 * streak[..., None])
    rough = 0.85 + mortar * 0.1 - streak * 0.2
    save('brick', base, height, rough, nstrength=10)


# ---------- assi di legno verniciate (case) ----------
def siding():
    boards = 16  # assi per tile (tile = 3 m)
    v = (yy * boards) % 1
    lap = v  # ogni asse sporge in basso
    height = lap * 0.8 + fractal(N, 1.4, lo=30) * 0.1
    grain = fractal(N, 1.0, lo=4)
    grain = blur(np.roll(grain, 0, 0), 0)  # venature
    wear = sstep(0.55, 0.85, fractal(N, 2.0, lo=3)) * fractal(N, 0.8, lo=60)
    shadow = sstep(0.9, 1.0, v)
    base = np.ones((N, N, 3)) * rgb(215, 210, 200)
    base = base * (0.9 + 0.1 * grain[..., None])
    base = mix(base, rgb(95, 80, 62), wear * 0.8)  # vernice scrostata: legno sotto
    base = base * (1 - 0.5 * shadow[..., None]) * (1 - 0.3 * fractal(N, 2.4, lo=2)[..., None])
    rough = 0.7 + wear * 0.2
    save('siding', base, height, rough, nstrength=6)


# ---------- tegole bituminose ----------
def shingles():
    rows, cols = 20, 10
    v = yy * rows
    row = np.floor(v).astype(int)
    u = xx * cols + ((row * 37) % 5) * 0.2
    col = np.floor(u).astype(int)
    fv = v % 1
    fu = u % 1
    gap = 1 - sstep(0.0, 0.05, np.minimum(fu, 1 - fu))
    height = fv * 0.8 - gap * 0.4 + fractal(N, 0.6, lo=120) * 0.3
    tone = (np.sin((row * 31 + col % cols * 17) * 12.9898) * 43758.5) % 1
    base = mix(rgb(52, 50, 50), rgb(78, 74, 70), tone)
    base = base * (0.75 + 0.4 * fractal(N, 0.5, lo=150)[..., None])
    moss = sstep(0.6, 0.8, fractal(N, 2.2, lo=2)) * (1 - fv)
    base = mix(base, rgb(48, 60, 36), moss * 0.6)
    base *= (1 - 0.5 * sstep(0.85, 1.0, fv))[..., None]
    rough = 0.85 - fractal(N, 2.0, lo=3) * 0.25
    save('shingles', base, height, rough, nstrength=8)


# ---------- pavimento in legno ----------
def wood():
    planks = 8
    v = yy * planks
    row = np.floor(v).astype(int)
    u = xx * 2 + ((row * 0.37) % 1)
    seam = 1 - sstep(0.0, 0.02, np.minimum(np.minimum(v % 1, 1 - v % 1), np.minimum(u % 1, 1 - u % 1) * 4 / planks))
    tone = (np.sin(row * 91.7) * 4375.5) % 1
    ring = np.sin((yy * N * 0.6 + fractal(N, 2.0, lo=2) * 60 + row * 13)) * 0.5 + 0.5
    base = mix(rgb(120, 82, 52), rgb(84, 56, 36), tone)
    base = base * (0.85 + 0.2 * ring[..., None])
    base = mix(base, rgb(30, 22, 16), seam)
    height = (1 - seam) * 0.8 + ring * 0.05
    rough = 0.55 + ring * 0.1 + seam * 0.3
    save('wood', base, height, rough, nstrength=6)


# ---------- terreno: erba rada e fango ----------
def ground():
    blades = fractal(N, 0.4, lo=180)
    patch = fractal(N, 2.4, lo=1)
    mud = sstep(0.45, 0.62, patch)
    leaves = (fractal(N, 0.8, lo=80) > 0.74).astype(float)
    grass = mix(rgb(34, 46, 26), rgb(62, 74, 38), blades)
    grass = mix(grass, rgb(58, 52, 34), fractal(N, 1.8, lo=6) * 0.5)  # erba secca
    dirt = mix(rgb(44, 36, 28), rgb(66, 54, 40), fractal(N, 1.0, lo=40))
    base = mix(grass, dirt, mud)
    base = mix(base, rgb(70, 48, 26), leaves * 0.6)
    height = blades * 0.5 * (1 - mud) + fractal(N, 1.6, lo=10) * 0.5
    puddle = sstep(0.8, 0.84, patch)
    base *= (1 - 0.4 * puddle[..., None])
    rough = 0.9 - mud * 0.2 - puddle * 0.75
    save('ground', base, height, rough, nstrength=4)


# ---------- corteccia ----------
def bark():
    n = 512
    y2, x2 = np.mgrid[0:n, 0:n] / n
    ridges = fractal(n, 1.2, lo=8)
    # stira in verticale: solchi lunghi
    ridges = np.real(np.fft.ifft2(np.fft.fft2(ridges) * np.exp(-((np.fft.fftfreq(n)[:, None] * 40) ** 2))))
    ridges = (ridges - ridges.min()) / (ridges.max() - ridges.min())
    detail = fractal(n, 0.8, lo=60)
    height = ridges * 0.8 + detail * 0.2
    base = mix(rgb(30, 26, 22), rgb(86, 76, 64), height)
    lichen = sstep(0.65, 0.8, fractal(n, 2.0, lo=3))
    base = mix(base, rgb(80, 92, 70), lichen * 0.4)
    rough = 0.9 * np.ones_like(height)
    global N
    save('bark', base, height, rough, nstrength=14)


# ---------- metallo verniciato e arrugginito ----------
def metal():
    n = 512
    rust = sstep(0.55, 0.8, fractal(n, 2.0, lo=2, seed=5)) * (0.5 + 0.5 * fractal(n, 0.6, lo=60, seed=6))
    scratch = fractal(n, 0.3, lo=150, seed=7)
    paint = np.ones((n, n, 3)) * rgb(60, 64, 66) * (0.9 + 0.15 * scratch[..., None])
    base = mix(paint, rgb(96, 52, 28), rust)
    height = rust * 0.6 + scratch * 0.1
    rough = 0.45 + rust * 0.5
    met = 0.6 * (1 - rust)
    save('metal', base, height, rough, metal=met, nstrength=5)


def fill_transparent(img):
    """Colora i pixel trasparenti con il colore medio: niente bordi o riquadri neri se una GPU ignora l'alfa."""
    m = img[..., 3] > .5
    img[~m, :3] = img[m, :3].mean(0)


# ---------- fogliame: atlante di foglie con canale alfa ----------
def foliage():
    n = 512
    img = np.zeros((n, n, 4))
    r = np.random.default_rng(11)
    yy2, xx2 = np.mgrid[0:n, 0:n].astype(np.float32)
    # rametti
    for _ in range(700):
        cx, cy = r.uniform(30, n - 30, 2)
        ang = r.uniform(0, np.pi * 2)
        L, W = r.uniform(18, 34), r.uniform(7, 12)
        dx, dy = xx2 - cx, yy2 - cy
        a = dx * np.cos(ang) + dy * np.sin(ang)
        b = -dx * np.sin(ang) + dy * np.cos(ang)
        t = np.clip(a / L, -1, 1)
        inside = (np.abs(a) < L) & (np.abs(b) < W * np.sqrt(np.maximum(1 - t * t, 0)))
        c = rgb(*r.choice([(38, 58, 28), (52, 72, 34), (66, 80, 38), (74, 62, 30), (44, 52, 30)])) * r.uniform(0.7, 1.15)
        shade = 0.75 + 0.25 * (b / W)
        vein = np.abs(b) < 0.8
        col = c[None, None, :] * np.clip(shade, 0.5, 1.1)[..., None]
        col[vein] *= 0.8
        img[inside, :3] = col[inside]
        img[inside, 3] = 1
    # bordo trasparente per evitare cuciture
    edge = np.minimum(np.minimum(xx2, n - 1 - xx2), np.minimum(yy2, n - 1 - yy2))
    img[edge < 4, 3] = 0
    fill_transparent(img)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/foliage.png', optimize=True)
    print('ok foliage')


# ---------- ciuffi d'erba con alfa ----------
def grasscard():
    w, h = 256, 128
    img = np.zeros((h, w, 4))
    r = np.random.default_rng(3)
    for _ in range(140):
        x0 = r.uniform(4, w - 4)
        hh = r.uniform(40, h - 4)
        lean = r.uniform(-25, 25)
        c = rgb(*r.choice([(48, 64, 30), (70, 82, 40), (88, 84, 48), (40, 54, 28)]))
        for yi in range(int(hh)):
            t = yi / hh
            x = x0 + lean * t * t
            half = 2.2 * (1 - t) + 0.3
            xa, xb = int(max(0, x - half)), int(min(w - 1, x + half))
            img[h - 1 - yi, xa:xb + 1, :3] = c * (0.55 + 0.5 * t)
            img[h - 1 - yi, xa:xb + 1, 3] = 1
    fill_transparent(img)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/grass.png', optimize=True)
    print('ok grass')


if __name__ == '__main__':
    asphalt(); concrete(); brick(); siding(); shingles(); wood(); ground(); bark(); metal(); foliage(); grasscard()
