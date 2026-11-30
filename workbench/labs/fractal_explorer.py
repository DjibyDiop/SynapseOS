"""
Lab 9: Fractal Explorer (Mandelbrot & Julia Sets)
==================================================
100% offline, zero-dependency interactive fractal mathematics lab:
  1. Mandelbrot Set  — c-plane iteration map z_{n+1} = z_n^2 + c
  2. Julia Sets      — fixed c, varying z_0 across the complex plane
  3. Zoom & Pan      — interactive viewport navigation + mouse click zoom
  4. Colour Mapping  — 7 smooth histogram-equalized palettes
  5. Math Lessons    — links complex numbers, sequences & K-12 curriculum

Runs on a 2009 MacBook Pro / potato-grade CPU with zero external imports.
Fully headless-compatible (fast_forward_generations works without GTK/Cairo).
"""

import math
import time
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1.  PALETTES  (R, G, B bytes each 0-255)  — 7 hand-crafted gradient stops
# ---------------------------------------------------------------------------

PALETTES: Dict[str, List[Tuple[int, int, int]]] = {
    "classic":    [(0, 0, 0), (0, 0, 128), (0, 64, 255), (0, 200, 255),
                   (255, 255, 100), (255, 128, 0), (200, 0, 0), (255, 255, 255)],
    "fire":       [(0, 0, 0), (60, 0, 0), (160, 20, 0), (255, 80, 0),
                   (255, 200, 0), (255, 255, 100), (255, 255, 255), (255, 255, 255)],
    "ocean":      [(0, 0, 20), (0, 20, 80), (0, 80, 160), (0, 160, 220),
                   (40, 220, 220), (160, 255, 220), (220, 255, 240), (255, 255, 255)],
    "purple":     [(5, 0, 20), (40, 0, 80), (120, 0, 180), (200, 60, 255),
                   (255, 160, 255), (255, 220, 255), (200, 255, 220), (255, 255, 255)],
    "grayscale":  [(0, 0, 0), (32, 32, 32), (64, 64, 64), (128, 128, 128),
                   (180, 180, 180), (210, 210, 210), (235, 235, 235), (255, 255, 255)],
    "neon":       [(0, 0, 0), (0, 60, 0), (0, 200, 0), (0, 255, 120),
                   (100, 255, 0), (255, 255, 0), (255, 80, 0), (255, 255, 255)],
    "ice":        [(0, 0, 40), (0, 60, 120), (0, 140, 200), (80, 200, 255),
                   (180, 230, 255), (220, 245, 255), (240, 250, 255), (255, 255, 255)],
}
PALETTE_NAMES: List[str] = list(PALETTES.keys())


def _lerp_color(c1: Tuple[int, int, int],
                c2: Tuple[int, int, int],
                t: float) -> Tuple[int, int, int]:
    """Linear interpolate between two RGB triples; t in [0, 1]."""
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def palette_color(stops: List[Tuple[int, int, int]],
                  t: float) -> Tuple[int, int, int]:
    """
    Map a normalised value t in [0, 1] to an RGB colour via the gradient stops.
    t = 0 -> first stop; t = 1 -> last stop.
    """
    if t <= 0.0:
        return stops[0]
    if t >= 1.0:
        return stops[-1]
    n = len(stops) - 1
    idx = int(t * n)
    idx = min(idx, n - 1)
    local_t = t * n - idx
    return _lerp_color(stops[idx], stops[idx + 1], local_t)


# ---------------------------------------------------------------------------
# 2.  MANDELBROT / JULIA ITERATION KERNEL
#     Pure Python — works on any CPU; Cairo renderer calls cell-cached kernel.
# ---------------------------------------------------------------------------

_LOG2 = math.log(2.0)


def mandelbrot_iter(cx: float, cy: float, max_iter: int) -> Tuple[int, float]:
    """
    Iterate z <- z^2 + c (c fixed = (cx, cy), z starts at 0).
    Returns (escape_iter, smooth_t) where smooth_t in [0, 1].
    escape_iter == max_iter means the point stayed bounded (inside set).
    """
    # Fast cardioid & period-2 bulb check avoids max_iter loops in the interior
    q = (cx - 0.25) ** 2 + cy * cy
    if q * (q + (cx - 0.25)) <= 0.25 * cy * cy:
        return max_iter, 0.0
    if (cx + 1.0) ** 2 + cy * cy <= 0.0625:
        return max_iter, 0.0

    zx, zy = 0.0, 0.0
    for i in range(max_iter):
        zx2, zy2 = zx * zx, zy * zy
        if zx2 + zy2 > 4.0:
            log_zn = math.log(zx2 + zy2) * 0.5
            nu = math.log(max(log_zn / _LOG2, 1e-12)) / _LOG2
            smooth = max(0.0, min(1.0, (i + 1 - nu) / max_iter))
            return i, smooth
        zy = 2.0 * zx * zy + cy
        zx = zx2 - zy2 + cx
    return max_iter, 0.0


def julia_iter(zx: float, zy: float,
               cx: float, cy: float, max_iter: int) -> Tuple[int, float]:
    """
    Iterate z <- z^2 + c (c = (cx, cy) fixed, z_0 = (zx, zy) varies).
    Returns (escape_iter, smooth_t).
    """
    for i in range(max_iter):
        zx2, zy2 = zx * zx, zy * zy
        if zx2 + zy2 > 4.0:
            log_zn = math.log(zx2 + zy2) * 0.5
            nu = math.log(max(log_zn / _LOG2, 1e-12)) / _LOG2
            smooth = max(0.0, min(1.0, (i + 1 - nu) / max_iter))
            return i, smooth
        zy = 2.0 * zx * zy + cy
        zx = zx2 - zy2 + cx
    return max_iter, 0.0


# ---------------------------------------------------------------------------
# 3.  VIEWPORT — maps canvas pixels <-> complex plane
# ---------------------------------------------------------------------------

class FractalViewport:
    """Encapsulates the complex-plane window and all zoom/pan state."""

    PRESETS: Dict[str, Dict[str, Any]] = {
        "mandelbrot": {
            "cx": -0.5, "cy": 0.0, "radius": 1.5,
            "julia_c": None,
            "label_en": "Full Mandelbrot Set",
            "label_fr": "Ensemble de Mandelbrot complet",
        },
        "seahorse": {
            "cx": -0.743643887037151, "cy": 0.13182590420531,
            "radius": 0.0001512,
            "julia_c": None,
            "label_en": "Seahorse Valley (deep zoom)",
            "label_fr": "Vallée des hippocampes (zoom profond)",
        },
        "elephant": {
            "cx": 0.3005507, "cy": 0.0005,
            "radius": 0.004,
            "julia_c": None,
            "label_en": "Elephant Valley",
            "label_fr": "Vallée des éléphants",
        },
        "julia_cc": {
            "cx": 0.0, "cy": 0.0, "radius": 1.5,
            "julia_c": (-0.7269, 0.1889),
            "label_en": "Julia c = -0.727 + 0.189i (swirling tendrils)",
            "label_fr": "Julia c = -0,727 + 0,189i (spirales)",
        },
        "julia_dragon": {
            "cx": 0.0, "cy": 0.0, "radius": 1.5,
            "julia_c": (-0.4, 0.6),
            "label_en": "Julia c = -0.4 + 0.6i (dragon)",
            "label_fr": "Julia c = -0,4 + 0,6i (dragon)",
        },
        "julia_rabbit": {
            "cx": 0.0, "cy": 0.0, "radius": 1.5,
            "julia_c": (-0.123, 0.745),
            "label_en": "Julia c = -0.123 + 0.745i (Douady's rabbit)",
            "label_fr": "Julia c = -0,123 + 0,745i (lapin de Douady)",
        },
        "julia_dendrite": {
            "cx": 0.0, "cy": 0.0, "radius": 1.5,
            "julia_c": (0.0, 1.0),
            "label_en": "Julia c = i (dendrite / infinite branching)",
            "label_fr": "Julia c = i (dendrite / branchement infini)",
        },
    }

    def __init__(self, preset_key: str = "mandelbrot"):
        self.current_preset: str = preset_key
        self._apply_preset(preset_key)

    def _apply_preset(self, key: str) -> None:
        p = self.PRESETS.get(key, self.PRESETS["mandelbrot"])
        self.cx: float = p["cx"]
        self.cy: float = p["cy"]
        self.base_radius: float = p["radius"]
        self.radius: float = p["radius"]
        self.julia_c: Optional[Tuple[float, float]] = p.get("julia_c")
        self._preset_data = p

    def label(self, lang: str = "en") -> str:
        k = "label_fr" if lang == "fr" else "label_en"
        return self._preset_data.get(k, self.current_preset)

    def pixel_to_complex(self, px: int, py: int, w: int, h: int) -> Tuple[float, float]:
        """Convert canvas (px, py) to complex (re, im)."""
        aspect = w / h if h > 0 else 1.0
        re = self.cx + (px / max(w, 1) - 0.5) * 2.0 * self.radius * aspect
        im = self.cy - (py / max(h, 1) - 0.5) * 2.0 * self.radius
        return re, im

    def zoom(self, factor: float, px: Optional[int] = None,
             py: Optional[int] = None, w: int = 400, h: int = 400) -> None:
        """Zoom by factor centred on pixel (px, py) or the view centre."""
        if px is not None and py is not None:
            target_re, target_im = self.pixel_to_complex(px, py, w, h)
            self.cx = target_re + (self.cx - target_re) * factor
            self.cy = target_im + (self.cy - target_im) * factor
        self.radius = max(1e-13, min(10.0, self.radius * factor))

    def pan(self, dx_frac: float, dy_frac: float) -> None:
        """Pan by fraction of the current radius."""
        self.cx += dx_frac * self.radius * 2.0
        self.cy += dy_frac * self.radius * 2.0

    def reset_to_preset(self, key: str = "mandelbrot") -> None:
        self.current_preset = key
        self._apply_preset(key)


# ---------------------------------------------------------------------------
# 4.  RENDERING ENGINE — rasterises fractal into an RGB pixel buffer
# ---------------------------------------------------------------------------

class FractalRenderer:
    """
    Pure-Python fractal rasteriser with grid-cell output for ultra-fast Cairo blits.
    """

    def __init__(self):
        self.palette_key: str = "classic"
        self.max_iter: int = 80
        self.supersample: bool = False

    def render_to_buffer(self, viewport: FractalViewport,
                         w: int, h: int) -> bytearray:
        """
        Returns a flat bytearray of length w * h * 3 (RGB, row-major).
        """
        stops = PALETTES.get(self.palette_key, PALETTES["classic"])
        buf = bytearray(w * h * 3)
        is_julia = viewport.julia_c is not None
        jcx, jcy = viewport.julia_c if is_julia else (0.0, 0.0)
        aspect = w / h if h > 0 else 1.0
        re_start = viewport.cx - viewport.radius * aspect
        re_step = (2.0 * viewport.radius * aspect) / max(w, 1)
        im_start = viewport.cy + viewport.radius
        im_step = (2.0 * viewport.radius) / max(h, 1)
        m_iter = self.max_iter

        for py in range(h):
            im = im_start - py * im_step
            row_off = py * w * 3
            for px in range(w):
                re = re_start + px * re_step
                if is_julia:
                    n, t = julia_iter(re, im, jcx, jcy, m_iter)
                else:
                    n, t = mandelbrot_iter(re, im, m_iter)

                if n == m_iter:
                    r, g, b = 0, 0, 0
                else:
                    r, g, b = palette_color(stops, t)

                off = row_off + px * 3
                buf[off] = r
                buf[off + 1] = g
                buf[off + 2] = b
        return buf

    def render_low_res_grid(self, viewport: FractalViewport,
                            w: int, h: int, scale: int = 4) -> Tuple[int, int, bytearray]:
        """
        Renders at (w // scale) x (h // scale) and returns (sw, sh, small_buf).
        Cairo can draw sw * sh rectangles of size (scale x scale) — 16x fewer calls!
        """
        sw = max(w // max(scale, 1), 8)
        sh = max(h // max(scale, 1), 8)
        small = self.render_to_buffer(viewport, sw, sh)
        return sw, sh, small

    def render_low_res(self, viewport: FractalViewport,
                       w: int, h: int, scale: int = 4) -> bytearray:
        """
        Renders at (w//scale) x (h//scale) then box-upscales to w * h * 3 bytearray.
        """
        sw, sh, small = self.render_low_res_grid(viewport, w, h, scale=scale)
        buf = bytearray(w * h * 3)
        for py in range(h):
            sp_y = py * sh // h
            for px in range(w):
                sp_x = px * sw // w
                s_off = (sp_y * sw + sp_x) * 3
                d_off = (py * w + px) * 3
                buf[d_off] = small[s_off]
                buf[d_off + 1] = small[s_off + 1]
                buf[d_off + 2] = small[s_off + 2]
        return buf


# ---------------------------------------------------------------------------
# 5.  CURRICULUM FACTS  (K-12 math lessons embedded in the lab)
# ---------------------------------------------------------------------------

FRACTAL_FACTS: List[Dict[str, str]] = [
    {
        "fact_en": "A complex number z = a + bi has a real part a and an imaginary part b, where i^2 = -1.",
        "fact_fr": "Un nombre complexe z = a + bi possède une partie réelle a et imaginaire b, avec i^2 = -1.",
    },
    {
        "fact_en": "The Mandelbrot set is all complex numbers c where z_{n+1} = z_n^2 + c stays bounded from z_0 = 0.",
        "fact_fr": "L'ensemble de Mandelbrot regroupe les c pour lesquels z_{n+1} = z_n^2 + c reste borné.",
    },
    {
        "fact_en": "Julia sets use the same equation z_{n+1} = z_n^2 + c, but c is fixed and z_0 varies.",
        "fact_fr": "Les ensembles de Julia utilisent z_{n+1} = z_n^2 + c avec c fixé et z_0 variable.",
    },
    {
        "fact_en": "The Mandelbrot boundary has infinite length and Hausdorff dimension 2.",
        "fact_fr": "La frontière de Mandelbrot a une complexité infinie et une dimension fractale égale à 2.",
    },
    {
        "fact_en": "Zooming reveals self-similar mini-Mandelbrot copies at every scale!",
        "fact_fr": "Zoomer révèle des copies auto-similaires de Mandelbrot à toutes les échelles !",
    },
    {
        "fact_en": "|z|^2 = a^2 + b^2 is the squared modulus. Whenever |z| > 2, the orbit escapes to infinity.",
        "fact_fr": "|z|^2 = a^2 + b^2 est le module au carré. Si |z| > 2, l'orbite diverge vers l'infini.",
    },
    {
        "fact_en": "Escape-time colouring maps how many steps it took to escape |z| > 2. Inside points are black.",
        "fact_fr": "La coloration mesure le temps d'échappement avant |z| > 2. L'intérieur reste noir.",
    },
    {
        "fact_en": "Smooth colouring avoids banding using: smooth_i = i + 1 - log2(log2|z|).",
        "fact_fr": "La coloration lissée élimine les bandes via smooth_i = i + 1 - log2(log2|z|).",
    },
]


# ---------------------------------------------------------------------------
# 6.  LAB CLASS — standard SynapseOS Lab interface
# ---------------------------------------------------------------------------

class FractalExplorerLab:
    """
    Lab 9: Fractal Explorer (Mandelbrot & Julia Sets)
    Standard SynapseOS lab interface with sliders, step_physics, telemetry, and buffer caching.
    """

    LAB_ID = "fractal_explorer"
    LAB_NAME_EN = "🌀 Lab 9: Fractal Explorer"
    LAB_NAME_FR = "🌀 Lab 9: Explorateur Fractale"

    PRESET_KEYS: List[str] = list(FractalViewport.PRESETS.keys())

    VARIABLE_SPECS = [
        {
            "key": "preset_idx",
            "label": "Fractal Preset (0=Mandelbrot..6=Dendrite)",
            "desc": "Switch between Mandelbrot valleys & classic Julia sets",
            "min": 0.0,
            "max": float(len(FractalViewport.PRESETS) - 1),
            "step": 1.0,
            "default": 0.0,
        },
        {
            "key": "max_iter",
            "label": "Max Iterations (Detail Depth)",
            "desc": "Higher iterations reveal sharper fractal boundary filaments",
            "min": 20.0,
            "max": 240.0,
            "step": 10.0,
            "default": 80.0,
        },
        {
            "key": "palette_idx",
            "label": "Colour Palette (0-6)",
            "desc": "7 smooth escape-time colour gradients",
            "min": 0.0,
            "max": float(len(PALETTE_NAMES) - 1),
            "step": 1.0,
            "default": 0.0,
        },
        {
            "key": "zoom_level",
            "label": "Zoom Power (2^z)",
            "desc": "Logarithmic magnification into the complex plane",
            "min": 0.0,
            "max": 12.0,
            "step": 0.25,
            "default": 0.0,
        },
        {
            "key": "julia_re",
            "label": "Julia Real c_re",
            "desc": "Real component of c for Julia set morphing",
            "min": -1.2,
            "max": 1.2,
            "step": 0.05,
            "default": -0.73,
        },
        {
            "key": "julia_im",
            "label": "Julia Imag c_im",
            "desc": "Imaginary component of c for Julia set morphing",
            "min": -1.2,
            "max": 1.2,
            "step": 0.05,
            "default": 0.19,
        },
    ]

    def __init__(self):
        self.params: Dict[str, float] = {s["key"]: s["default"] for s in self.VARIABLE_SPECS}
        self.viewport = FractalViewport("mandelbrot")
        self.renderer = FractalRenderer()
        self.lang: str = "en"

        self.current_preset: str = "mandelbrot"
        self.palette_idx: int = 0
        self.max_iter: int = 80
        self.render_w: int = 320
        self.render_h: int = 240

        self.step_count: int = 0
        self.total_pixels_rendered: int = 0
        self.total_frames: int = 0
        self.last_render_ms: float = 0.0
        self.best_ever: float = 0.0   # peak Mpix/s throughput
        self.generation: int = 0
        self.history_best: List[float] = []
        self.history_avg: List[float] = []
        self._fact_idx: int = 0

        # Frame cache so static 60 FPS GTK redraws do 0 extra iteration work
        self._cache_key: Optional[Tuple[Any, ...]] = None
        self._cache_grid: Optional[Tuple[int, int, bytearray]] = None

    def _invalidate_cache(self) -> None:
        self._cache_key = None
        self._cache_grid = None

    def get_cached_low_res_grid(self, w: int, h: int, scale: int = 4) -> Tuple[int, int, bytearray, bool]:
        """
        Returns (sw, sh, small_buf, cache_hit). Only re-computes pixels when view/params change.
        """
        key = (
            round(self.viewport.cx, 12),
            round(self.viewport.cy, 12),
            round(self.viewport.radius, 14),
            self.viewport.julia_c,
            self.max_iter,
            self.renderer.palette_key,
            w,
            h,
            scale,
        )
        if self._cache_key == key and self._cache_grid is not None:
            sw, sh, buf = self._cache_grid
            return sw, sh, buf, True

        t0 = time.perf_counter()
        sw, sh, buf = self.renderer.render_low_res_grid(self.viewport, w, h, scale=scale)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        self.last_render_ms = dt_ms
        px_count = sw * sh
        self.total_pixels_rendered += px_count
        self.total_frames += 1
        mpix_s = (px_count / 1_000_000.0) / max(dt_ms / 1000.0, 1e-9)
        if mpix_s > self.best_ever:
            self.best_ever = mpix_s

        self._cache_key = key
        self._cache_grid = (sw, sh, buf)
        return sw, sh, buf, False

    def update_param(self, key: str, val: Any) -> None:
        if key == "preset":
            self.current_preset = str(val)
            self.viewport.reset_to_preset(self.current_preset)
            if self.current_preset in self.PRESET_KEYS:
                self.params["preset_idx"] = float(self.PRESET_KEYS.index(self.current_preset))
            self.params["zoom_level"] = 0.0
            if self.viewport.julia_c is not None:
                self.params["julia_re"] = round(self.viewport.julia_c[0], 3)
                self.params["julia_im"] = round(self.viewport.julia_c[1], 3)
            self._invalidate_cache()
        elif key == "preset_idx":
            idx = int(round(float(val))) % len(self.PRESET_KEYS)
            self.params["preset_idx"] = float(idx)
            self.update_param("preset", self.PRESET_KEYS[idx])
        elif key == "palette_idx":
            self.palette_idx = int(round(float(val))) % len(PALETTE_NAMES)
            self.params["palette_idx"] = float(self.palette_idx)
            self.renderer.palette_key = PALETTE_NAMES[self.palette_idx]
            self._invalidate_cache()
        elif key == "max_iter":
            self.max_iter = max(10, min(500, int(round(float(val)))))
            self.params["max_iter"] = float(self.max_iter)
            self.renderer.max_iter = self.max_iter
            self._invalidate_cache()
        elif key == "zoom_level":
            z = max(0.0, min(14.0, float(val)))
            self.params["zoom_level"] = z
            self.viewport.radius = max(1e-13, self.viewport.base_radius / (2.0 ** z))
            self._invalidate_cache()
        elif key in ("julia_re", "julia_im"):
            self.params[key] = float(val)
            self.viewport.julia_c = (self.params["julia_re"], self.params["julia_im"])
            self._invalidate_cache()
        elif key == "zoom_in":
            self.viewport.zoom(0.5)
            self.params["zoom_level"] = min(14.0, self.params.get("zoom_level", 0.0) + 1.0)
            self._invalidate_cache()
        elif key == "zoom_out":
            self.viewport.zoom(2.0)
            self.params["zoom_level"] = max(0.0, self.params.get("zoom_level", 0.0) - 1.0)
            self._invalidate_cache()
        elif key == "pan_left":
            self.viewport.pan(-0.2, 0.0)
            self._invalidate_cache()
        elif key == "pan_right":
            self.viewport.pan(0.2, 0.0)
            self._invalidate_cache()
        elif key == "pan_up":
            self.viewport.pan(0.0, -0.2)
            self._invalidate_cache()
        elif key == "pan_down":
            self.viewport.pan(0.0, 0.2)
            self._invalidate_cache()
        elif key == "zoom_at":
            px, py, factor, w, h = val
            self.viewport.zoom(factor, px, py, w, h)
            delta_z = -math.log2(max(factor, 1e-6))
            self.params["zoom_level"] = max(0.0, min(14.0, self.params.get("zoom_level", 0.0) + delta_z))
            self._invalidate_cache()
        elif key == "lang":
            self.lang = str(val)
        elif key == "render_size":
            self.render_w, self.render_h = int(val[0]), int(val[1])

    def step_physics(self) -> bool:
        """
        Advances interactive math ticker (cycles educational facts periodically).
        """
        self.step_count += 1
        if self.step_count % 120 == 0:
            self._fact_idx = (self._fact_idx + 1) % len(FRACTAL_FACTS)
            self.generation += 1
            return True
        return False

    def modify_brain_structure(self, delta_neurons: int = 0, delta_synapses: int = 0) -> Dict[str, Any]:
        """Uniform lab interface: adjusts iteration depth and palette cycling."""
        if delta_neurons != 0:
            self.update_param("max_iter", self.max_iter + delta_neurons * 10)
        if delta_synapses != 0:
            self.update_param("palette_idx", self.palette_idx + delta_synapses)
        return {
            "total_nodes": self.max_iter,
            "hidden_nodes": len(PALETTE_NAMES),
            "enabled_synapses": self.total_frames,
        }

    def get_state(self) -> Dict[str, Any]:
        fact = FRACTAL_FACTS[self._fact_idx % len(FRACTAL_FACTS)]
        label = self.viewport.label(self.lang)
        return {
            "lab": self.LAB_NAME_EN,
            "generation": self.generation,
            "preset": self.current_preset,
            "viewport_label": label,
            "is_julia": self.viewport.julia_c is not None,
            "julia_c": self.viewport.julia_c,
            "cx": round(self.viewport.cx, 8),
            "cy": round(self.viewport.cy, 8),
            "radius": round(self.viewport.radius, 10),
            "max_iter": self.max_iter,
            "palette": PALETTE_NAMES[self.palette_idx],
            "palette_idx": self.palette_idx,
            "total_pixels": self.total_pixels_rendered,
            "total_frames": self.total_frames,
            "last_render_ms": round(self.last_render_ms, 1),
            "best_ever": round(self.best_ever, 3),
            "math_fact": fact["fact_fr"] if self.lang == "fr" else fact["fact_en"],
            "preset_keys": self.PRESET_KEYS,
            "palette_names": PALETTE_NAMES,
        }

    def get_telemetry(self) -> Dict[str, Any]:
        """Standard SynapseOS Studio telemetry contract."""
        st = self.get_state()
        best_val = self.history_best[-1] if self.history_best else self.best_ever
        avg_val = self.history_avg[-1] if self.history_avg else self.best_ever
        st.update({
            "best_fitness": round(best_val, 3),
            "avg_fitness": round(avg_val, 3),
            "champion_nodes": self.max_iter,
            "champion_synapses": len(PALETTE_NAMES),
            "params": dict(self.params),
        })
        return st

    def fast_forward_generations(self, n: int = 10) -> Dict[str, Any]:
        """
        Renders n headless frames across presets & palettes and returns benchmark telemetry.
        """
        w, h = 80, 60
        self.renderer.max_iter = self.max_iter
        total_px = 0
        t0 = time.perf_counter()

        for step in range(n):
            self.generation += 1
            self._fact_idx = (self._fact_idx + 1) % len(FRACTAL_FACTS)
            preset_key = self.PRESET_KEYS[step % len(self.PRESET_KEYS)]
            self.viewport.reset_to_preset(preset_key)
            self.renderer.palette_key = PALETTE_NAMES[step % len(PALETTE_NAMES)]

            frame_t0 = time.perf_counter()
            self.renderer.render_to_buffer(self.viewport, w, h)
            frame_ms = (time.perf_counter() - frame_t0) * 1000.0

            px_count = w * h
            total_px += px_count
            self.total_pixels_rendered += px_count
            self.total_frames += 1
            self.last_render_ms = frame_ms

            mpix_s = (px_count / 1_000_000) / max(frame_ms / 1000.0, 1e-9)
            if mpix_s > self.best_ever:
                self.best_ever = mpix_s
            self.history_best.append(round(self.best_ever, 4))
            self.history_avg.append(round(mpix_s, 4))

        elapsed = time.perf_counter() - t0
        avg_mpix_s = (total_px / 1_000_000) / max(elapsed, 1e-9)

        # Restore preset from params for interactive view
        idx = int(round(self.params.get("preset_idx", 0.0))) % len(self.PRESET_KEYS)
        self.current_preset = self.PRESET_KEYS[idx]
        self.viewport.reset_to_preset(self.current_preset)
        self.palette_idx = int(round(self.params.get("palette_idx", 0.0))) % len(PALETTE_NAMES)
        self.renderer.palette_key = PALETTE_NAMES[self.palette_idx]
        self._invalidate_cache()

        telem = self.get_telemetry()
        telem.update({
            "avg_mpix_per_sec": round(avg_mpix_s, 4),
            "elapsed_ms": round(elapsed * 1000, 1),
            "preset_count": len(self.PRESET_KEYS),
            "palette_count": len(PALETTE_NAMES),
        })
        return telem
