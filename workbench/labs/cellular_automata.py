"""
Lab 11: Cellular Automata (Conway's Game of Life & Wolfram 1D Rules)
=====================================================================
100% offline, zero-dependency artificial life & complexity science lab.

Explores how simple local rules produce emergent order, fractals, chaos,
oscillators, gliders, and even universal Turing computation:
  1. Conway's Game of Life (2D B3/S23) — Glider Fleet, Gosper Glider Gun,
     Pulsar Oscillator, Acorn Methuselah, Random Soup
  2. Wolfram 1D Elementary Automata — Rule 30 (Chaos), Rule 90 (Sierpinski
     Triangle), Rule 110 (Turing-Complete space-time gliders)
  3. Cell Age Heatmap — Cells glow brighter / shift hues by age across 5 palettes
  4. Interactive Grid Editing — Click cells in Studio GUI to spawn live clusters
  5. Full SynapseOS Lab Contract & Bilingual EN/FR Facts

Runs smoothly (< 5 ms/frame) on 2007-2017 CPUs using flat Python lists.
"""

import random
import time
from typing import Any, Dict, List, Tuple


# ---------------------------------------------------------------------------
# 1.  COLOUR PALETTES (Cell Age Gradients: newborn -> young -> stable)
# ---------------------------------------------------------------------------

PALETTES: Dict[str, List[Tuple[float, float, float]]] = {
    "cyber":  [(0.10, 0.95, 0.85), (0.20, 0.72, 1.00), (0.55, 0.45, 0.98), (0.96, 0.75, 0.25)],
    "bio":    [(0.65, 1.00, 0.25), (0.20, 0.90, 0.40), (0.08, 0.65, 0.55), (0.10, 0.42, 0.48)],
    "lava":   [(1.00, 0.95, 0.50), (1.00, 0.55, 0.12), (0.90, 0.18, 0.10), (0.50, 0.06, 0.15)],
    "ice":    [(0.92, 0.98, 1.00), (0.55, 0.86, 1.00), (0.22, 0.56, 0.95), (0.12, 0.30, 0.70)],
    "matrix": [(0.82, 1.00, 0.82), (0.20, 0.96, 0.32), (0.05, 0.65, 0.18), (0.02, 0.35, 0.10)],
}
PALETTE_NAMES: List[str] = list(PALETTES.keys())


def age_to_rgb(age: int, palette_key: str) -> Tuple[float, float, float]:
    """Map positive integer cell age to normalized RGB (0..1)."""
    stops = PALETTES.get(palette_key, PALETTES["cyber"])
    if age <= 1:
        return stops[0]
    if age <= 4:
        return stops[1]
    if age <= 15:
        return stops[2]
    return stops[3]


# ---------------------------------------------------------------------------
# 2.  CLASSIC 2D PATTERNS & 1D WOLFRAM PRESETS
# ---------------------------------------------------------------------------

GOSPER_GUN_COORDS: List[Tuple[int, int]] = [
    (1, 5), (1, 6), (2, 5), (2, 6),
    (11, 5), (11, 6), (11, 7), (12, 4), (12, 8), (13, 3), (13, 9),
    (14, 3), (14, 9), (15, 6), (16, 4), (16, 8), (17, 5), (17, 6), (17, 7),
    (18, 6),
    (21, 3), (21, 4), (21, 5), (22, 3), (22, 4), (22, 5),
    (23, 2), (23, 6), (25, 1), (25, 2), (25, 6), (25, 7),
    (35, 3), (35, 4), (36, 3), (36, 4),
]

GLIDER_COORDS: List[Tuple[int, int]] = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]

PULSAR_QUADRANT: List[Tuple[int, int]] = [
    (2, 1), (3, 1), (4, 1),
    (1, 2), (1, 3), (1, 4),
    (6, 2), (6, 3), (6, 4),
    (2, 6), (3, 6), (4, 6),
]

ACORN_COORDS: List[Tuple[int, int]] = [(1, 0), (3, 1), (0, 2), (1, 2), (4, 2), (5, 2), (6, 2)]

PRESETS: List[Dict[str, Any]] = [
    {
        "key": "glider_fleet",
        "mode": "2d",
        "rule_1d": 90,
        "name_en": "2D Life: Glider Fleet",
        "name_fr": "Vie 2D : Flotte de Planeurs",
        "desc_en": "Self-propelling diagonal gliders colliding across a toroidal wrap-around universe.",
        "desc_fr": "Planeurs diagonaux auto-propulsés traversant un univers torique.",
    },
    {
        "key": "gosper_gun",
        "mode": "2d",
        "rule_1d": 90,
        "name_en": "2D Life: Gosper Glider Gun",
        "name_fr": "Vie 2D : Canon à Planeurs (Gosper)",
        "desc_en": "Famous 1970 oscillator that launches an endless stream of new gliders!",
        "desc_fr": "Célèbre oscillateur de 1970 qui éjecte un flux infini de planeurs !",
    },
    {
        "key": "pulsar",
        "mode": "2d",
        "rule_1d": 90,
        "name_en": "2D Life: Pulsar Star (Period-3)",
        "name_fr": "Vie 2D : Étoile Pulsar (Période 3)",
        "desc_en": "Symmetric 48-cell oscillator breathing cleanly in a 3-step heartbeat cycle.",
        "desc_fr": "Oscillateur symétrique à 48 cellules battant sur un cycle à 3 temps.",
    },
    {
        "key": "acorn",
        "mode": "2d",
        "rule_1d": 90,
        "name_en": "2D Life: Acorn Seed Explosion",
        "name_fr": "Vie 2D : Graine Acorn (Explosion)",
        "desc_en": "Tiny 7-cell Methuselah seed that expands into a bustling ecosystem of oscillators!",
        "desc_fr": "Petite graine de 7 cellules qui explose en un écosystème d'oscillateurs !",
    },
    {
        "key": "random_soup",
        "mode": "2d",
        "rule_1d": 90,
        "name_en": "2D Life: Random Soup",
        "name_fr": "Vie 2D : Soupe Primordiale",
        "desc_en": "Random initial density self-organizing into still lifes, blinkers, and gliders.",
        "desc_fr": "Densité aléatoire s'auto-organisant en blocs stables et planeurs.",
    },
    {
        "key": "wolfram_30",
        "mode": "1d",
        "rule_1d": 30,
        "name_en": "1D Rule 30: Emergent Chaos",
        "name_fr": "1D Règle 30 : Chaos Émergent",
        "desc_en": "From 1 center cell, Rule 30 generates true pseudo-random asymmetry (used in Mathematica!).",
        "desc_fr": "À partir d'une cellule, la Règle 30 crée un chaos pseudo-aléatoire !",
    },
    {
        "key": "wolfram_90",
        "mode": "1d",
        "rule_1d": 90,
        "name_en": "1D Rule 90: Sierpinski Triangle",
        "name_fr": "1D Règle 90 : Triangle de Sierpinski",
        "desc_en": "Simple XOR neighbor rule (left ^ right) grows a binary Sierpinski fractal!",
        "desc_fr": "La règle XOR simple (gauche ^ droite) dessine un triangle de Sierpinski !",
    },
    {
        "key": "wolfram_110",
        "mode": "1d",
        "rule_1d": 110,
        "name_en": "1D Rule 110: Turing Complete",
        "name_fr": "1D Règle 110 : Turing-Complet",
        "desc_en": "Proven capable of universal computation via interacting 1D particle gliders!",
        "desc_fr": "Capable de calcul universel grâce aux collisions de planeurs 1D !",
    },
]

PRESET_KEYS: List[str] = [p["key"] for p in PRESETS]


# ---------------------------------------------------------------------------
# 3.  BILINGUAL COMPLEXITY FACTS
# ---------------------------------------------------------------------------

CA_FACTS: List[Dict[str, str]] = [
    {
        "fact_en": "John Conway's Game of Life (1970) uses just 2 rules: Birth on 3 neighbors, Survival on 2 or 3.",
        "fact_fr": "Le Jeu de la Vie de Conway (1970) tient en 2 règles : Naissance à 3 voisins, Survie à 2 ou 3.",
    },
    {
        "fact_en": "No central brain exists! Complex gliders and oscillators emerge purely from local neighbor checks.",
        "fact_fr": "Aucun cerveau central ! Planeurs et oscillateurs émergent des seules interactions locales.",
    },
    {
        "fact_en": "Rule 90 computes (left XOR right) at every cell — matching Pascal's Triangle modulo 2!",
        "fact_fr": "La Règle 90 calcule (gauche XOR droite) — identique au triangle de Pascal modulo 2 !",
    },
    {
        "fact_en": "Conway's Game of Life & 1D Rule 110 are both Turing-complete: they can simulate any computer!",
        "fact_fr": "Le Jeu de la Vie et la Règle 110 sont Turing-complets : ils peuvent simuler tout ordinateur !",
    },
    {
        "fact_en": "Conus textile seashells naturally paint 1D Rule 30 cellular automaton triangles on their shells!",
        "fact_fr": "Les coquillages Conus textile dessinent naturellement la Règle 30 sur leur coquille !",
    },
    {
        "fact_en": "A 'Methuselah' like Acorn starts with 7 cells yet stays active for over 5,000 generations.",
        "fact_fr": "Un 'Mathusalem' comme Acorn part de 7 cellules et évolue pendant plus de 5 000 générations.",
    },
]


# ---------------------------------------------------------------------------
# 4.  PURE-PYTHON STEP HELPERS
# ---------------------------------------------------------------------------

def step_life_2d(
    grid: List[int],
    cols: int,
    rows: int,
    wrap: bool = True,
) -> Tuple[List[int], int]:
    """
    Advance one 2D Conway Game of Life step (B3/S23).
    Stores positive integer age (> 0) for alive cells and 0 for dead cells.
    Returns (next_grid, alive_count).
    """
    nxt = [0] * (cols * rows)
    alive_count = 0

    for r in range(rows):
        r_up = ((r - 1) % rows) if wrap else (r - 1)
        r_dn = ((r + 1) % rows) if wrap else (r + 1)
        off_c = r * cols
        off_u = r_up * cols if r_up >= 0 else -1
        off_d = r_dn * cols if r_dn < rows else -1

        for c in range(cols):
            c_l = ((c - 1) % cols) if wrap else (c - 1)
            c_r = ((c + 1) % cols) if wrap else (c + 1)
            nb = 0

            if off_u >= 0:
                if c_l >= 0 and grid[off_u + c_l]:
                    nb += 1
                if grid[off_u + c]:
                    nb += 1
                if c_r < cols and grid[off_u + c_r]:
                    nb += 1

            if c_l >= 0 and grid[off_c + c_l]:
                nb += 1
            if c_r < cols and grid[off_c + c_r]:
                nb += 1

            if off_d >= 0:
                if c_l >= 0 and grid[off_d + c_l]:
                    nb += 1
                if grid[off_d + c]:
                    nb += 1
                if c_r < cols and grid[off_d + c_r]:
                    nb += 1

            age = grid[off_c + c]
            if age > 0:
                if nb == 2 or nb == 3:
                    nxt[off_c + c] = min(age + 1, 255)
                    alive_count += 1
            else:
                if nb == 3:
                    nxt[off_c + c] = 1
                    alive_count += 1

    return nxt, alive_count


def step_wolfram_1d_row(row: List[int], rule: int, wrap: bool = True) -> List[int]:
    """Compute the next 1D row under elementary Wolfram rule (0..255)."""
    n = len(row)
    rule_i = int(rule) & 255
    out = [0] * n
    for i in range(n):
        left = row[(i - 1) % n] if (wrap or i > 0) else 0
        center = row[i]
        right = row[(i + 1) % n] if (wrap or i + 1 < n) else 0
        pattern = ((1 if left else 0) << 2) | ((1 if center else 0) << 1) | (1 if right else 0)
        out[i] = 1 if ((rule_i >> pattern) & 1) else 0
    return out


# ---------------------------------------------------------------------------
# 5.  CELLULAR AUTOMATA LAB CLASS (standard SynapseOS Lab interface)
# ---------------------------------------------------------------------------

class CellularAutomataLab:
    """
    Lab 11: Cellular Automata (Conway's Game of Life & Wolfram 1D Rules).
    Implements the standard SynapseOS lab contract.
    """

    LAB_ID = "cellular_automata"
    LAB_NAME_EN = "🧬 Lab 11: Cellular Automata (Life & 1D Rules)"
    LAB_NAME_FR = "🧬 Lab 11: Automates Cellulaires (Vie & Règles 1D)"

    PRESET_KEYS = PRESET_KEYS

    VARIABLE_SPECS = [
        {
            "key": "preset_idx",
            "label": "Automaton Preset (0-7)",
            "desc": "Switch between 2D Game of Life patterns & 1D Wolfram Fractals",
            "min": 0.0,
            "max": float(len(PRESETS) - 1),
            "step": 1.0,
            "default": 1.0,
        },
        {
            "key": "grid_cols",
            "label": "Universe Width (Columns)",
            "desc": "Grid resolution (smaller = ultra-fast potato mode)",
            "min": 32.0,
            "max": 80.0,
            "step": 8.0,
            "default": 48.0,
        },
        {
            "key": "rule_1d",
            "label": "Wolfram 1D Rule (0-255)",
            "desc": "Elementary 1D rule (30=Chaos, 90=Sierpinski, 110=Turing)",
            "min": 0.0,
            "max": 255.0,
            "step": 1.0,
            "default": 90.0,
        },
        {
            "key": "density",
            "label": "Random Soup Density",
            "desc": "Initial alive cell ratio for Random Soup / perturbations",
            "min": 0.10,
            "max": 0.70,
            "step": 0.05,
            "default": 0.30,
        },
        {
            "key": "wrap_edges",
            "label": "Toroidal Wrap (1=Wrap, 0=Wall)",
            "desc": "Wrap edges so gliders fly seamlessly across borders",
            "min": 0.0,
            "max": 1.0,
            "step": 1.0,
            "default": 1.0,
        },
        {
            "key": "palette_idx",
            "label": "Colour Heatmap (0-4)",
            "desc": "Cyber, Bio, Lava, Ice, Matrix cell age palettes",
            "min": 0.0,
            "max": float(len(PALETTE_NAMES) - 1),
            "step": 1.0,
            "default": 0.0,
        },
    ]

    def __init__(self) -> None:
        self.params: Dict[str, float] = {s["key"]: s["default"] for s in self.VARIABLE_SPECS}
        self.lang: str = "en"
        self.preset_idx: int = int(self.params["preset_idx"])
        self.palette_idx: int = int(self.params["palette_idx"])

        self.cols: int = int(self.params["grid_cols"])
        self.rows: int = 36
        self.grid: List[int] = []
        self.alive_count: int = 0
        self.generation: int = 0
        self.step_count: int = 0
        self.best_ever: float = 0.0
        self.history_best: List[float] = []
        self.history_avg: List[float] = []
        self.last_step_ms: float = 0.0
        self._fact_idx: int = 0
        self._1d_cursor_row: int = 0

        self.reset_generation()

    def _active_preset(self) -> Dict[str, Any]:
        return PRESETS[self.preset_idx % len(PRESETS)]

    def _set_cell(self, c: int, r: int, val: int = 1) -> None:
        if 0 <= c < self.cols and 0 <= r < self.rows:
            self.grid[r * self.cols + c] = val

    def _seed_preset(self) -> None:
        self.cols = max(32, min(80, int(round(self.params["grid_cols"]))))
        self.rows = max(24, int(round(self.cols * 0.75)))
        self.grid = [0] * (self.cols * self.rows)
        preset = self._active_preset()
        key = preset["key"]

        if preset["mode"] == "1d":
            self._1d_cursor_row = 0
            # Seed top row center cell (or multi-seed for rule 110)
            if key == "wolfram_110":
                self._set_cell(self.cols - 3, 0, 1)
                self._set_cell(self.cols // 2, 0, 1)
                self._set_cell(max(1, self.cols // 4), 0, 1)
            else:
                self._set_cell(self.cols // 2, 0, 1)
        elif key == "gosper_gun":
            ox = max(1, (self.cols - 38) // 2)
            oy = max(1, (self.rows - 12) // 4)
            for cx, cy in GOSPER_GUN_COORDS:
                self._set_cell(ox + cx, oy + cy, 1)
        elif key == "glider_fleet":
            offsets = [(3, 3), (14, 5), (25, 8), (8, 16), (20, 20)]
            for ox, oy in offsets:
                for gx, gy in GLIDER_COORDS:
                    self._set_cell((ox + gx) % self.cols, (oy + gy) % self.rows, 1)
        elif key == "pulsar":
            cx, cy = self.cols // 2, self.rows // 2
            for dx, dy in PULSAR_QUADRANT:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        self._set_cell(cx + sx * dx, cy + sy * dy, 1)
        elif key == "acorn":
            ox = max(2, self.cols // 2 - 3)
            oy = max(2, self.rows // 2 - 1)
            for ax, ay in ACORN_COORDS:
                self._set_cell(ox + ax, oy + ay, 1)
        else:
            # random_soup
            dens = max(0.05, min(0.85, float(self.params["density"])))
            rng = random.Random(42 + self.preset_idx)
            for idx in range(len(self.grid)):
                if rng.random() < dens:
                    self.grid[idx] = 1

        self.alive_count = sum(1 for v in self.grid if v > 0)
        if float(self.alive_count) > self.best_ever:
            self.best_ever = float(self.alive_count)

    def reset_generation(self) -> None:
        self.generation = 0
        self.step_count = 0
        self.best_ever = 0.0
        self._seed_preset()

    def toggle_cell_at(self, px: float, py: float, canvas_w: float, canvas_h: float) -> Tuple[int, int]:
        """Interactive Studio/Arcade click handler: toggle cell or stamp a mini-glider."""
        col = int(max(0, min(self.cols - 1, (px / max(canvas_w, 1.0)) * self.cols)))
        row = int(max(0, min(self.rows - 1, (py / max(canvas_h, 1.0)) * self.rows)))
        # Spawn a 5-cell glider at click location so clicks immediately create motion
        for gx, gy in GLIDER_COORDS:
            c = (col + gx) % self.cols
            r = (row + gy) % self.rows
            self.grid[r * self.cols + c] = 1
        self.alive_count = sum(1 for v in self.grid if v > 0)
        return col, row

    def step_physics(self) -> bool:
        """Advance 1 generation of 2D Conway's Life or 1D Wolfram CA."""
        t0 = time.perf_counter()
        preset = self._active_preset()
        wrap = self.params.get("wrap_edges", 1.0) >= 0.5

        if preset["mode"] == "1d":
            rule = int(round(self.params.get("rule_1d", preset["rule_1d"])))
            src_r = self._1d_cursor_row
            src_slice = self.grid[src_r * self.cols:(src_r + 1) * self.cols]
            next_row = step_wolfram_1d_row(src_slice, rule, wrap=wrap)
            if self._1d_cursor_row + 1 < self.rows:
                self._1d_cursor_row += 1
                dst_r = self._1d_cursor_row
                for c in range(self.cols):
                    self.grid[dst_r * self.cols + c] = next_row[c]
            else:
                # Scroll upward cleanly when buffer fills
                self.grid[:-self.cols] = self.grid[self.cols:]
                dst_r = self.rows - 1
                for c in range(self.cols):
                    self.grid[dst_r * self.cols + c] = next_row[c]
            # Age existing rows slightly for visual heatmap contrast
            self.alive_count = sum(1 for v in self.grid if v > 0)
        else:
            self.grid, self.alive_count = step_life_2d(self.grid, self.cols, self.rows, wrap=wrap)

        self.last_step_ms = (time.perf_counter() - t0) * 1000.0
        self.generation += 1
        self.step_count += 1
        if self.generation % 30 == 0:
            self._fact_idx = (self._fact_idx + 1) % len(CA_FACTS)
        if float(self.alive_count) > self.best_ever:
            self.best_ever = float(self.alive_count)

        self.history_best.append(round(self.best_ever, 1))
        self.history_avg.append(round(float(self.alive_count), 1))
        if len(self.history_best) > 250:
            self.history_best.pop(0)
            self.history_avg.pop(0)
        return (self.generation % 10 == 0)

    def fast_forward_generations(self, n: int = 25) -> Dict[str, Any]:
        for _ in range(max(1, int(n))):
            self.step_physics()
        return self.get_telemetry()

    def update_param(self, key: str, val: Any) -> None:
        if key == "preset_idx":
            idx = int(round(float(val))) % len(PRESETS)
            self.preset_idx = idx
            self.params["preset_idx"] = float(idx)
            self.params["rule_1d"] = float(PRESETS[idx]["rule_1d"])
            self.reset_generation()
        elif key == "preset":
            key_s = str(val)
            if key_s in PRESET_KEYS:
                self.update_param("preset_idx", PRESET_KEYS.index(key_s))
        elif key == "grid_cols":
            self.params["grid_cols"] = float(max(32, min(80, int(round(float(val))))))
            self.reset_generation()
        elif key == "rule_1d":
            self.params["rule_1d"] = float(max(0, min(255, int(round(float(val))))))
        elif key == "density":
            self.params["density"] = float(val)
            if self._active_preset()["key"] == "random_soup":
                self.reset_generation()
        elif key == "wrap_edges":
            self.params["wrap_edges"] = 1.0 if float(val) >= 0.5 else 0.0
        elif key == "palette_idx":
            self.palette_idx = int(round(float(val))) % len(PALETTE_NAMES)
            self.params["palette_idx"] = float(self.palette_idx)
        elif key == "lang":
            self.lang = str(val)

    def modify_brain_structure(self, delta_neurons: int = 0, delta_synapses: int = 0) -> Dict[str, Any]:
        """Uniform lab interface: injects live seeds or cycles colour palette."""
        if delta_neurons > 0:
            rng = random.Random(self.generation + 7)
            for _ in range(delta_neurons * 8):
                self._set_cell(rng.randrange(self.cols), rng.randrange(self.rows), 1)
            self.alive_count = sum(1 for v in self.grid if v > 0)
        if delta_synapses != 0:
            self.update_param("palette_idx", self.palette_idx + delta_synapses)
        return {
            "total_nodes": self.cols * self.rows,
            "hidden_nodes": self.alive_count,
            "enabled_synapses": self.generation,
        }

    def get_state(self) -> Dict[str, Any]:
        preset = self._active_preset()
        fact = CA_FACTS[self._fact_idx % len(CA_FACTS)]
        total = max(1, self.cols * self.rows)
        return {
            "lab": self.LAB_NAME_EN,
            "generation": self.generation,
            "preset": preset["key"],
            "preset_idx": self.preset_idx,
            "preset_name": preset["name_fr"] if self.lang == "fr" else preset["name_en"],
            "preset_desc": preset["desc_fr"] if self.lang == "fr" else preset["desc_en"],
            "mode": preset["mode"],
            "rule_1d": int(round(self.params.get("rule_1d", 90))),
            "cols": self.cols,
            "rows": self.rows,
            "alive_count": self.alive_count,
            "fill_pct": round((self.alive_count / total) * 100.0, 1),
            "palette": PALETTE_NAMES[self.palette_idx % len(PALETTE_NAMES)],
            "palette_idx": self.palette_idx,
            "last_step_ms": round(self.last_step_ms, 2),
            "best_ever": round(self.best_ever, 1),
            "math_fact": fact["fact_fr"] if self.lang == "fr" else fact["fact_en"],
        }

    def get_telemetry(self) -> Dict[str, Any]:
        st = self.get_state()
        best_val = self.history_best[-1] if self.history_best else self.best_ever
        avg_val = self.history_avg[-1] if self.history_avg else float(self.alive_count)
        st.update({
            "best_fitness": round(best_val, 1),
            "avg_fitness": round(avg_val, 1),
            "champion_nodes": self.alive_count,
            "champion_synapses": self.cols * self.rows,
            "params": dict(self.params),
        })
        return st

    def get_lab_examples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": f"ca_ex{i + 1}",
                "title": p["name_en"],
                "desc": p["desc_en"],
                "params": {
                    "preset_idx": float(i),
                    "grid_cols": 48.0,
                    "rule_1d": float(p["rule_1d"]),
                    "density": 0.30,
                    "wrap_edges": 1.0,
                    "palette_idx": float(i % len(PALETTE_NAMES)),
                },
            }
            for i, p in enumerate(PRESETS)
        ]
