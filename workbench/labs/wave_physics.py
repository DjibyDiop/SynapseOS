"""
Lab 12: Wave & Acoustics Physics (Interference, Beats & Fourier Harmonics)
==========================================================================
100% offline, zero-dependency wave mechanics & acoustics lab:
  1. Superposition Principle   - y(x, t) = y1(x, t) + y2(x, t)
  2. Interference & Phase      - Constructive (0 rad) vs Destructive (pi rad)
  3. Acoustic Beats            - Beat envelope frequency f_beat = |f1 - f2|
  4. Standing Waves            - Counter-propagating waves forming fixed nodes
  5. Fourier Harmonics         - Square-wave synthesis from odd harmonics
  6. Curriculum Facts & Hints  - Bilingual EN/FR physics facts

Runs smoothly (< 1 ms/frame) on 2007-2017 CPUs using pure Python stdlib.
"""

import math
import time
from typing import Any, Dict, List, Tuple


PRESETS: List[Dict[str, Any]] = [
    {
        "key": "constructive",
        "name_en": "Constructive Interference (In Phase)",
        "name_fr": "Interférence Constructive (En phase)",
        "freq1": 3.0,
        "freq2": 3.0,
        "phase_deg": 0.0,
        "amp1": 1.0,
        "amp2": 1.0,
        "harmonics": 1,
        "desc_en": "Two identical waves in phase add crests together to double peak amplitude!",
        "desc_fr": "Deux ondes en phase additionnent leurs crêtes et doublent l'amplitude !",
    },
    {
        "key": "destructive",
        "name_en": "Destructive Interference (180° Out of Phase)",
        "name_fr": "Interférence Destructive (Opposition de phase 180°)",
        "freq1": 3.0,
        "freq2": 3.0,
        "phase_deg": 180.0,
        "amp1": 1.0,
        "amp2": 1.0,
        "harmonics": 1,
        "desc_en": "Active noise-cancelling! A 180° phase shift makes wave 2 cancel wave 1 flat!",
        "desc_fr": "Réduction active de bruit ! Déphasées de 180°, les deux ondes s'annulent !",
    },
    {
        "key": "beats",
        "name_en": "Acoustic Beats (f1=4.0 vs f2=4.6)",
        "name_fr": "Battements Acoustiques (f1=4,0 vs f2=4,6)",
        "freq1": 4.0,
        "freq2": 4.6,
        "phase_deg": 0.0,
        "amp1": 1.0,
        "amp2": 1.0,
        "harmonics": 1,
        "desc_en": "Slightly mismatched frequencies pulse at beat rate f_beat = |f1 - f2|.",
        "desc_fr": "Deux fréquences proches pulsent à la fréquence de battement |f1 - f2|.",
    },
    {
        "key": "standing",
        "name_en": "Standing Wave Guitar String (4th Harmonic)",
        "name_fr": "Onde Stationnaire sur Corde (4e Harmonique)",
        "freq1": 4.0,
        "freq2": -4.0,
        "phase_deg": 0.0,
        "amp1": 1.0,
        "amp2": 1.0,
        "harmonics": 1,
        "desc_en": "Oppositely travelling waves freeze into fixed Nodes (zero motion) & Antinodes.",
        "desc_fr": "Deux ondes opposées créent des Nœuds immobiles et des Ventres d'oscillation.",
    },
    {
        "key": "fourier_square",
        "name_en": "Fourier Square-Wave Synthesis (Harmonics)",
        "name_fr": "Synthèse de Fourier (Onde Carrée)",
        "freq1": 2.0,
        "freq2": 2.0,
        "phase_deg": 0.0,
        "amp1": 1.0,
        "amp2": 0.0,
        "harmonics": 5,
        "desc_en": "Adds odd sine harmonics (f, 3f, 5f, 7f...) to sculpt sharp digital square waves!",
        "desc_fr": "Additionne les harmoniques impairs (f, 3f, 5f...) pour former un signal carré !",
    },
    {
        "key": "damped_chirp",
        "name_en": "Resonance & Asymmetric Chord (3:2 Fifth)",
        "name_fr": "Résonance & Accord Quinte Parfaite (3:2)",
        "freq1": 3.0,
        "freq2": 4.5,
        "phase_deg": 45.0,
        "amp1": 1.0,
        "amp2": 0.85,
        "harmonics": 2,
        "desc_en": "Musical fifth ratio (3:2) creates periodic harmonic locking across cycles.",
        "desc_fr": "Le rapport musical 3:2 (quinte juste) produit un motif harmonique régulier.",
    },
]

PRESET_KEYS: List[str] = [p["key"] for p in PRESETS]

WAVE_FACTS: List[Dict[str, str]] = [
    {
        "fact_en": "Superposition Principle: total displacement equals y(x,t) = y1(x,t) + y2(x,t) at every point.",
        "fact_fr": "Principe de superposition : l'élongation totale vaut y(x,t) = y1(x,t) + y2(x,t) en tout point.",
    },
    {
        "fact_en": "Wave equation: speed v = frequency f x wavelength lambda (sound in air ~ 340 m/s).",
        "fact_fr": "Relation d'onde : célérité v = fréquence f x longueur d'onde lambda (son ~ 340 m/s).",
    },
    {
        "fact_en": "Noise-cancelling headphones emit an inverted 180° antiphase wave for destructive interference!",
        "fact_fr": "Les casques antibruit émettent une onde inversée à 180° créant une interférence destructive !",
    },
    {
        "fact_en": "Fourier's Theorem: ANY periodic sound or signal is a sum of pure sine waves!",
        "fact_fr": "Théorème de Fourier : TOUT signal périodique est une somme d'ondes sinusoïdales pures !",
    },
    {
        "fact_en": "Musicians tune instruments using acoustic beats: as |f1 - f2| -> 0, wobbling slows and stops.",
        "fact_fr": "Les musiciens accordent à l'oreille grâce aux battements : quand |f1 - f2| -> 0, l'onde se stabilise.",
    },
]


class WavePhysicsLab:
    """
    Lab 12: Wave & Acoustics Physics Simulator.
    Standard SynapseOS lab contract.
    """

    LAB_ID = "wave_physics"
    LAB_NAME_EN = "🌊 Lab 12: Wave & Acoustics Physics"
    LAB_NAME_FR = "🌊 Lab 12: Physique des Ondes & Acoustique"

    PRESET_KEYS = PRESET_KEYS

    VARIABLE_SPECS = [
        {
            "key": "preset_idx",
            "label": "Wave Experiment Preset (0-5)",
            "desc": "Constructive, Destructive (180°), Beats, Standing Wave, Fourier Square, 3:2 Fifth",
            "min": 0.0,
            "max": float(len(PRESETS) - 1),
            "step": 1.0,
            "default": 2.0,
        },
        {
            "key": "freq1",
            "label": "Wave 1 Frequency (Hz-scaled)",
            "desc": "Spatial frequency of primary oscillator (negative reverses direction)",
            "min": 1.0,
            "max": 10.0,
            "step": 0.2,
            "default": 4.0,
        },
        {
            "key": "freq2",
            "label": "Wave 2 Frequency (Hz-scaled)",
            "desc": "Frequency of secondary wave (-f1 forms a Standing Wave)",
            "min": -10.0,
            "max": 10.0,
            "step": 0.2,
            "default": 4.6,
        },
        {
            "key": "phase_deg",
            "label": "Phase Shift Delta Phi (deg)",
            "desc": "0° = Constructive sum, 180° = Active Noise Cancellation",
            "min": 0.0,
            "max": 360.0,
            "step": 15.0,
            "default": 0.0,
        },
        {
            "key": "amp2",
            "label": "Wave 2 Amplitude Ratio",
            "desc": "Relative strength of Wave 2 (0 disables Wave 2 for pure Fourier synthesis)",
            "min": 0.0,
            "max": 1.5,
            "step": 0.1,
            "default": 1.0,
        },
        {
            "key": "harmonics",
            "label": "Fourier Harmonics Count",
            "desc": "Number of odd harmonics summed on Wave 1 (1=Pure Sine, 7=Square Wave)",
            "min": 1.0,
            "max": 9.0,
            "step": 1.0,
            "default": 1.0,
        },
    ]

    def __init__(self) -> None:
        self.params: Dict[str, float] = {s["key"]: s["default"] for s in self.VARIABLE_SPECS}
        self.lang: str = "en"
        self.preset_idx: int = int(self.params["preset_idx"])
        self.sim_time: float = 0.0
        self.generation: int = 0
        self.step_count: int = 0
        self.best_ever: float = 0.0  # Peak constructive amplitude or energy ratio (%)
        self.peak_amplitude: float = 0.0
        self.rms_energy: float = 0.0
        self.history_best: List[float] = []
        self.history_avg: List[float] = []
        self._fact_idx: int = 0
        self.last_step_ms: float = 0.0
        self._load_preset(self.preset_idx)
        self.step_physics()

    def _active_preset(self) -> Dict[str, Any]:
        return PRESETS[self.preset_idx % len(PRESETS)]

    def _load_preset(self, idx: int) -> None:
        p = PRESETS[idx % len(PRESETS)]
        self.preset_idx = idx % len(PRESETS)
        self.params["preset_idx"] = float(self.preset_idx)
        self.params["freq1"] = float(p["freq1"])
        self.params["freq2"] = float(p["freq2"])
        self.params["phase_deg"] = float(p["phase_deg"])
        self.params["amp2"] = float(p["amp2"])
        self.params["harmonics"] = float(p["harmonics"])

    def compute_waveform(self, n_samples: int = 160) -> Tuple[List[float], List[float], List[float]]:
        """
        Compute (wave1, wave2, combined) sampled uniformly over x in [0, 1].
        Returns three lists of length `n_samples`.
        """
        f1 = self.params["freq1"]
        f2 = self.params["freq2"]
        phi = math.radians(self.params["phase_deg"])
        a2 = self.params["amp2"]
        n_harm = max(1, min(9, int(round(self.params["harmonics"]))))
        t = self.sim_time
        two_pi = 2.0 * math.pi

        y1_list: List[float] = []
        y2_list: List[float] = []
        sum_list: List[float] = []

        inv_n = 1.0 / max(n_samples - 1, 1)
        for i in range(n_samples):
            x = i * inv_n
            # Fourier partial sum on Wave 1
            y1 = 0.0
            for k in range(n_harm):
                odd = 2 * k + 1
                y1 += (1.0 / odd) * math.sin(two_pi * odd * (f1 * x - t))
            if n_harm > 1:
                y1 *= (4.0 / math.pi) * 0.85

            # Wave 2 (can reverse direction if f2 < 0 -> standing wave)
            if abs(a2) > 1e-6:
                dir_t = t if f2 >= 0 else -t
                y2 = a2 * math.sin(two_pi * (abs(f2) * x - dir_t) + phi)
            else:
                y2 = 0.0

            y1_list.append(y1)
            y2_list.append(y2)
            sum_list.append(y1 + y2)

        return y1_list, y2_list, sum_list

    def synthesize_audio_clip(
        self,
        duration_sec: float = 0.45,
        base_hz: float = 110.0,
        sample_rate: int = 11025,
    ) -> bytes:
        """
        Synthesize real audible 16-bit mono PCM WAV bytes from the active Wave Physics config.
        Demonstrates interference silence at 180°, acoustic beats |f1-f2|, and Fourier timbre!
        """
        from workbench.audio_feedback import build_pcm_wav_bytes

        n_frames = max(64, int(duration_sec * sample_rate))
        f1 = abs(self.params["freq1"]) * base_hz
        f2 = abs(self.params["freq2"]) * base_hz
        phi = math.radians(self.params["phase_deg"])
        a2 = self.params["amp2"]
        n_harm = max(1, min(9, int(round(self.params["harmonics"]))))
        two_pi = 2.0 * math.pi
        fade_len = min(int(0.015 * sample_rate), n_frames // 6)

        samples: List[float] = []
        for idx in range(n_frames):
            t = idx / float(sample_rate)
            y1 = 0.0
            for k in range(n_harm):
                odd = 2 * k + 1
                y1 += (1.0 / odd) * math.sin(two_pi * odd * f1 * t)
            if n_harm > 1:
                y1 *= (4.0 / math.pi) * 0.85

            y2 = (a2 * math.sin(two_pi * f2 * t + phi)) if abs(a2) > 1e-6 else 0.0
            val = (y1 + y2) * 0.5  # keep headroom in [-1, 1] unless >2

            if fade_len > 0:
                if idx < fade_len:
                    val *= idx / float(fade_len)
                elif idx >= n_frames - fade_len:
                    val *= (n_frames - 1 - idx) / float(fade_len)
            samples.append(val)

        return build_pcm_wav_bytes(samples, sample_rate=sample_rate)

    def step_physics(self) -> bool:
        t0 = time.perf_counter()
        self.sim_time += 0.025
        self.step_count += 1
        _y1, _y2, y_sum = self.compute_waveform(96)
        self.peak_amplitude = max((abs(v) for v in y_sum), default=0.0)
        sq = sum(v * v for v in y_sum) / max(len(y_sum), 1)
        self.rms_energy = math.sqrt(sq)

        # Normalized score 0..100+ reflecting wave peak energy
        score = round(self.peak_amplitude * 50.0, 2)
        if score > self.best_ever:
            self.best_ever = score

        self.last_step_ms = (time.perf_counter() - t0) * 1000.0
        self.generation += 1
        if self.generation % 40 == 0:
            self._fact_idx = (self._fact_idx + 1) % len(WAVE_FACTS)
        self.history_best.append(round(self.best_ever, 2))
        self.history_avg.append(round(self.rms_energy * 50.0, 2))
        if len(self.history_best) > 250:
            self.history_best.pop(0)
            self.history_avg.pop(0)
        return (self.generation % 15 == 0)

    def fast_forward_generations(self, n: int = 20) -> Dict[str, Any]:
        for _ in range(max(1, int(n))):
            self.step_physics()
        return self.get_telemetry()

    def reset_generation(self) -> None:
        self.sim_time = 0.0
        self.generation = 0
        self.step_count = 0
        self.best_ever = 0.0
        self.history_best.clear()
        self.history_avg.clear()
        self.step_physics()

    def update_param(self, key: str, val: Any) -> None:
        if key == "preset_idx":
            self._load_preset(int(round(float(val))))
        elif key == "preset":
            s = str(val)
            if s in PRESET_KEYS:
                self._load_preset(PRESET_KEYS.index(s))
        elif key in ("freq1", "freq2", "phase_deg", "amp2", "harmonics"):
            self.params[key] = float(val)
        elif key == "lang":
            self.lang = str(val)

    def modify_brain_structure(self, delta_neurons: int = 0, delta_synapses: int = 0) -> Dict[str, Any]:
        """Uniform lab interface: adjusts Fourier harmonics count and phase shift."""
        if delta_neurons != 0:
            new_h = max(1.0, min(9.0, self.params["harmonics"] + delta_neurons))
            self.update_param("harmonics", new_h)
        if delta_synapses != 0:
            new_phi = (self.params["phase_deg"] + delta_synapses * 30.0) % 360.0
            self.update_param("phase_deg", new_phi)
        return {
            "total_nodes": int(round(self.params["harmonics"])),
            "hidden_nodes": int(round(self.params["phase_deg"])),
            "enabled_synapses": self.generation,
        }

    def get_state(self) -> Dict[str, Any]:
        p = self._active_preset()
        fact = WAVE_FACTS[self._fact_idx % len(WAVE_FACTS)]
        beat_hz = abs(abs(self.params["freq1"]) - abs(self.params["freq2"]))
        return {
            "lab": self.LAB_NAME_EN,
            "generation": self.generation,
            "preset": p["key"],
            "preset_idx": self.preset_idx,
            "preset_name": p["name_fr"] if self.lang == "fr" else p["name_en"],
            "preset_desc": p["desc_fr"] if self.lang == "fr" else p["desc_en"],
            "freq1": round(self.params["freq1"], 2),
            "freq2": round(self.params["freq2"], 2),
            "phase_deg": round(self.params["phase_deg"], 1),
            "amp2": round(self.params["amp2"], 2),
            "harmonics": int(round(self.params["harmonics"])),
            "beat_hz": round(beat_hz, 2),
            "peak_amplitude": round(self.peak_amplitude, 3),
            "rms_energy": round(self.rms_energy, 3),
            "best_ever": round(self.best_ever, 2),
            "last_step_ms": round(self.last_step_ms, 3),
            "math_fact": fact["fact_fr"] if self.lang == "fr" else fact["fact_en"],
        }

    def get_telemetry(self) -> Dict[str, Any]:
        st = self.get_state()
        best_val = self.history_best[-1] if self.history_best else self.best_ever
        avg_val = self.history_avg[-1] if self.history_avg else round(self.rms_energy * 50.0, 2)
        st.update({
            "best_fitness": round(best_val, 2),
            "avg_fitness": round(avg_val, 2),
            "champion_nodes": int(round(self.params["harmonics"])),
            "champion_synapses": int(round(self.params["phase_deg"])),
            "params": dict(self.params),
        })
        return st

    def get_lab_examples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": f"wv_ex{i + 1}",
                "title": p["name_en"],
                "desc": p["desc_en"],
                "params": {
                    "preset_idx": float(i),
                    "freq1": float(p["freq1"]),
                    "freq2": float(p["freq2"]),
                    "phase_deg": float(p["phase_deg"]),
                    "amp2": float(p["amp2"]),
                    "harmonics": float(p["harmonics"]),
                },
            }
            for i, p in enumerate(PRESETS)
        ]
