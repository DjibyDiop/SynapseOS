"""
Unit & Integration Tests for SynapseOS Phase 2:
  - Pure-Python NEAT Engine (`neat_core.py`)
  - All 6 Interactive Point-and-Click AI Labs (`moon_lander`, `raycast_car`, `rl_gridworld`, `cartpole_rl`, `nn_playground`, `swarm_ecosystem`)
  - Live Python Code Generator (`code_generator.py`)
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from workbench.labs.neat_core import NEATPopulation
from workbench.labs.moon_lander import NEATMoonLanderLab
from workbench.labs.raycast_car import NEATRaycastCarLab
from workbench.labs.rl_gridworld import RLGridWorldLab
from workbench.labs.cartpole_rl import CartPoleLab
from workbench.labs.nn_playground import NeuralPlaygroundLab
from workbench.labs.swarm_ecosystem import SwarmEcosystemLab
from workbench.code_generator import generate_lab_python_code


class TestSynapseWorkbenchLabs(unittest.TestCase):
    def test_neat_core_evolution(self):
        pop = NEATPopulation(num_inputs=4, num_outputs=2, pop_size=20)
        for g in pop.genomes:
            out = g.forward([0.5, -0.2, 0.1, 1.0])
            self.assertEqual(len(out), 2)
            g.fitness = sum(out)
        stats = pop.evolve_generation()
        self.assertEqual(stats["generation"], 1)
        self.assertGreaterEqual(stats["species_count"], 1)

    def test_lab1_moon_lander(self):
        lab = NEATMoonLanderLab()
        lab.update_param("pop_size", 20)
        lab.reset_generation()
        stats = lab.fast_forward_generations(3)
        self.assertGreaterEqual(stats["generation"], 4)
        code = generate_lab_python_code("moon_lander", lab.params, stats)
        self.assertIn("NEATMoonLanderLab", code)

    def test_lab2_raycast_car(self):
        lab = NEATRaycastCarLab()
        lab.update_param("pop_size", 15)
        lab.reset_generation()
        stats = lab.fast_forward_generations(2)
        self.assertGreaterEqual(stats["generation"], 3)
        code = generate_lab_python_code("raycast_car", lab.params, stats)
        self.assertIn("NEATRaycastCarLab", code)

    def test_lab3_rl_gridworld(self):
        lab = RLGridWorldLab()
        stats = lab.fast_forward_generations(15)
        self.assertGreaterEqual(stats["generation"], 15)
        code = generate_lab_python_code("rl_gridworld", lab.params, stats)
        self.assertIn("RLGridWorldLab", code)

    def test_lab4_cartpole_rl(self):
        lab = CartPoleLab()
        lab.update_param("pop_size", 15)
        lab.reset_generation()
        stats = lab.fast_forward_generations(2)
        self.assertGreaterEqual(stats["generation"], 3)
        code = generate_lab_python_code("cartpole_rl", lab.params, stats)
        self.assertIn("CartPoleLab", code)

    def test_lab5_nn_playground(self):
        lab = NeuralPlaygroundLab()
        stats = lab.fast_forward_generations(10)
        self.assertGreater(stats["best_fitness"], 50.0)
        code = generate_lab_python_code("nn_playground", lab.params, stats)
        self.assertIn("NeuralPlaygroundLab", code)

    def test_lab6_swarm_ecosystem(self):
        lab = SwarmEcosystemLab()
        lab.update_param("num_prey", 15)
        lab.reset_ecosystem()
        stats = lab.fast_forward_generations(2)
        self.assertGreaterEqual(stats["generation"], 3)
        code = generate_lab_python_code("swarm_ecosystem", lab.params, stats)
        self.assertIn("SwarmEcosystemLab", code)

    def test_lab7_prime_sliding_window_attention(self):
        from workbench.labs.prime_attention_lab import PrimeAttentionLab
        from cortex.prime_window import is_c_prime_available
        lab = PrimeAttentionLab()
        lab.update_param("window_size", 64.0)
        stats = lab.fast_forward_generations(3)
        self.assertGreater(stats["best_fitness"], stats["avg_fitness"])
        if is_c_prime_available():
            self.assertGreater(stats["c_tokens_per_sec"], 1000.0)
        else:
            self.assertGreater(stats["c_tokens_per_sec"], 0.0)
        code = generate_lab_python_code("prime_attention", lab.params, stats)
        self.assertIn("PrimeAttentionLab", code)

    def test_lab8_atom_molecule_physics(self):
        from workbench.labs.atom_physics import AtomPhysicsLab, TARGET_MOLECULES, ELEMENTS
        lab = AtomPhysicsLab()
        self.assertEqual(len(ELEMENTS), 7)
        self.assertEqual(len(TARGET_MOLECULES), 5)
        lab.update_param("temperature_k", 350.0)
        lab.update_param("pop_atoms", 8.0)
        stats = lab.fast_forward_generations(4)
        self.assertIn("Atom & Molecule Physics", stats["lab"])
        self.assertGreaterEqual(stats["molecules_formed"], 0)
        self.assertIn("target_molecule", stats)
        code = generate_lab_python_code("atom_physics", lab.params, stats)
        self.assertIn("AtomPhysicsLab", code)

    def test_lab9_fractal_explorer(self):
        from workbench.labs.fractal_explorer import (
            FractalExplorerLab,
            PALETTE_NAMES,
            mandelbrot_iter,
            julia_iter,
        )
        lab = FractalExplorerLab()
        self.assertEqual(len(PALETTE_NAMES), 7)
        self.assertEqual(len(lab.PRESET_KEYS), 7)

        # Interior origin (0, 0) stays bounded in Mandelbrot set
        it_in, _ = mandelbrot_iter(0.0, 0.0, 50)
        self.assertEqual(it_in, 50)
        # Exterior point (2.5, 0) escapes immediately
        it_out, _ = mandelbrot_iter(2.5, 0.0, 50)
        self.assertLess(it_out, 50)
        # Julia point check
        jit, _ = julia_iter(3.0, 0.0, -0.4, 0.6, 50)
        self.assertEqual(jit, 0)

        # Slider & zoom parameter API
        lab.update_param("max_iter", 100.0)
        lab.update_param("palette_idx", 2.0)
        lab.update_param("zoom_at", (160, 120, 0.5, 320, 240))
        sw, sh, buf, hit1 = lab.get_cached_low_res_grid(120, 80, scale=4)
        self.assertFalse(hit1)
        self.assertEqual(len(buf), sw * sh * 3)
        # Second call with identical params hits cache
        _, _, _, hit2 = lab.get_cached_low_res_grid(120, 80, scale=4)
        self.assertTrue(hit2)

        stats = lab.fast_forward_generations(4)
        self.assertIn("Fractal Explorer", stats["lab"])
        self.assertGreater(stats["total_pixels"], 0)
        self.assertGreater(stats["best_ever"], 0.0)
        self.assertIn("params", stats)
        code = generate_lab_python_code("fractal_explorer", lab.params, stats)
        self.assertIn("FractalExplorerLab", code)

    def test_lab10_lsystem_plant_generator(self):
        from workbench.labs.lsystem_plant import (
            LSystemPlantLab,
            PRESET_KEYS,
            PALETTE_NAMES,
            rewrite,
        )
        lab = LSystemPlantLab()
        self.assertEqual(len(PRESET_KEYS), 8)
        self.assertEqual(len(PALETTE_NAMES), 7)

        # Parallel rewriting length growth verification (Algae Fibonacci)
        s = rewrite("A", {"A": "AB", "B": "A"}, 5)
        self.assertEqual(len(s), 13)  # Fibonacci F_7 = 13

        # Koch snowflake edge count: 3 * 4^2 = 48 segments at 2 iterations
        lab.update_param("preset", "koch_snowflake")
        lab.update_param("iterations", 2)
        segs = lab.render_segments(400, 300)
        self.assertEqual(len(segs), 48)
        # All fitted coordinates stay within padded canvas bounds
        for x1, y1, x2, y2, _d in segs:
            self.assertTrue(0.0 <= x1 <= 400.0 and 0.0 <= x2 <= 400.0)
            self.assertTrue(0.0 <= y1 <= 300.0 and 0.0 <= y2 <= 300.0)

        # Slider contract & fast_forward
        for spec in lab.VARIABLE_SPECS:
            self.assertIn(spec["key"], lab.params)
        stats = lab.fast_forward_generations(4)
        self.assertGreater(stats["n_segments"], 0)
        self.assertGreater(stats["best_ever"], 0.0)
        self.assertIn("params", stats)
        code = generate_lab_python_code("lsystem_plant", lab.params, stats)
        self.assertIn("LSystemPlantLab", code)

    def test_lab11_cellular_automata(self):
        from workbench.labs.cellular_automata import (
            CellularAutomataLab,
            PRESET_KEYS,
            PALETTE_NAMES,
            step_life_2d,
            step_wolfram_1d_row,
        )
        lab = CellularAutomataLab()
        self.assertEqual(len(PRESET_KEYS), 8)
        self.assertEqual(len(PALETTE_NAMES), 5)

        # Conway Blinker oscillator test (period-2 horizontal <-> vertical)
        grid = [0] * 25
        grid[2 * 5 + 1] = grid[2 * 5 + 2] = grid[2 * 5 + 3] = 1
        g1, n1 = step_life_2d(grid, 5, 5, wrap=False)
        self.assertEqual(n1, 3)
        self.assertTrue(g1[1 * 5 + 2] > 0 and g1[2 * 5 + 2] > 0 and g1[3 * 5 + 2] > 0)
        g2, n2 = step_life_2d(g1, 5, 5, wrap=False)
        self.assertEqual(n2, 3)
        self.assertTrue(g2[2 * 5 + 1] > 0 and g2[2 * 5 + 2] > 0 and g2[2 * 5 + 3] > 0)

        # Wolfram 1D Rule 90 (XOR) test: [0,0,1,0,0] -> [0,1,0,1,0]
        r1 = step_wolfram_1d_row([0, 0, 1, 0, 0], rule=90)
        self.assertEqual(r1, [0, 1, 0, 1, 0])

        # Preset, interactive glider click & fast_forward
        lab.update_param("preset", "gosper_gun")
        before = lab.alive_count
        lab.toggle_cell_at(50.0, 50.0, 400.0, 300.0)
        self.assertGreaterEqual(lab.alive_count, before)
        stats = lab.fast_forward_generations(35)
        self.assertEqual(stats["generation"], 35)
        self.assertGreater(stats["best_ever"], 0.0)
        self.assertIn("params", stats)
        code = generate_lab_python_code("cellular_automata", lab.params, stats)
        self.assertIn("CellularAutomataLab", code)

    def test_lab12_wave_physics(self):
        from workbench.labs.wave_physics import WavePhysicsLab, PRESET_KEYS

        lab = WavePhysicsLab()
        self.assertEqual(len(PRESET_KEYS), 6)

        # Constructive interference at 0 deg doubles unit waves -> peak near 2.0
        lab.update_param("preset", "constructive")
        lab.fast_forward_generations(5)
        self.assertGreater(lab.peak_amplitude, 1.8)

        # Destructive interference at 180 deg cancels identical waves to ~0.0
        lab.update_param("preset", "destructive")
        lab.step_physics()
        self.assertLess(lab.peak_amplitude, 1e-6)

        # Beat frequency & Fourier harmonic check
        lab.update_param("preset", "beats")
        st = lab.fast_forward_generations(10)
        self.assertAlmostEqual(st["beat_hz"], 0.6, places=2)
        self.assertIn("params", st)
        code = generate_lab_python_code("wave_physics", lab.params, st)
        self.assertIn("WavePhysicsLab", code)

    def test_prime_c_engine_and_compressor(self):
        from cortex.prime_window import CortexSlidingWindowCompressor, benchmark_c_prime_engine, is_c_prime_available
        bench = benchmark_c_prime_engine(num_heads=8, head_dim=64, steps=200)
        self.assertEqual(round(bench["state_kb"], 2), 262.03)
        if is_c_prime_available():
            self.assertGreater(bench["tokens_per_sec"], 1000.0)
        else:
            self.assertGreater(bench["tokens_per_sec"], 0.0)

        comp = CortexSlidingWindowCompressor(window_tokens=20, head_dim=32)
        chunks = [
            "Irrelevant distractor paragraph about cooking pasta with tomatoes and basil.",
            "Second-order Taylor moment recurrence S2 retains associative passkeys in 262 KB L2 cache.",
            "Another distractor sentence about weather forecasts in Antarctica.",
            "Recent sliding window turn asking about PRIME Moment Attention memory scaling.",
        ]
        res = comp.compress_context("How does PRIME Moment Attention save memory in L2 cache?", chunks, max_evicted_keep=1)
        self.assertLess(res["compressed_tokens_est"], res["original_tokens_est"])
        self.assertIn("262 KB L2 cache", res["compressed_text"])

    def test_learning_pack_update_and_trophy_preservation(self):
        import tempfile
        from workbench.pack_manager import LearningPackManager

        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = LearningPackManager(base_dir=tmpdir)
            self.assertEqual(mgr.profile["active_pack_id"], "pack_1_core")
            self.assertEqual(len(mgr.get_kid_levels()), 7)

            # Award a student badge & verify points increase
            was_new = mgr.award_badge("pack_1_core_L1", points=100, stars=3)
            self.assertTrue(was_new)
            pts_before = mgr.profile["lifetime_points"]

            # Place a dummy old file inside active_pack/ to verify old pack files are purged
            dummy_old = os.path.join(mgr.pack_dir, "old_pack_cache.bin")
            with open(dummy_old, "wb") as f:
                f.write(b"X" * 4096)
            self.assertTrue(os.path.exists(dummy_old))

            # Upgrade to Pack 2 (Cyber Commander Mastery, Levels 8-14)
            res2 = mgr.upgrade_to_next_pack()
            self.assertEqual(res2["new_pack_id"], "pack_2_mastery")
            self.assertFalse(os.path.exists(dummy_old))  # Old pack file deleted to save space!
            self.assertGreater(res2["freed_bytes"], 4096)
            self.assertIn("pack_1_core_L1", res2["earned_badges"])
            self.assertIn("trophy_pack_1_core_complete", res2["earned_badges"])
            self.assertGreater(res2["lifetime_points"], pts_before)
            self.assertEqual(mgr.get_kid_levels()[0]["level"], 8)

            # Reload from disk to verify persistence across restarts
            mgr_reloaded = LearningPackManager(base_dir=tmpdir)
            self.assertEqual(mgr_reloaded.profile["active_pack_id"], "pack_2_mastery")
            self.assertIn("pack_1_core_L1", mgr_reloaded.profile["earned_badges"])
            self.assertEqual(mgr_reloaded.profile["lifetime_points"], res2["lifetime_points"])

    def test_gamified_features_shop_avatars_missions_and_analytics(self):
        import tempfile
        from workbench.pack_manager import (
            LearningPackManager,
            PLAYER_AVATARS,
            TROPHY_SHOP_ITEMS,
            WORLD_MAP_ZONES,
            ALL_TROPHY_PEDESTALS,
        )

        self.assertEqual(len(PLAYER_AVATARS), 6)
        self.assertEqual(len(TROPHY_SHOP_ITEMS), 4)
        self.assertEqual(len(WORLD_MAP_ZONES), 7)
        self.assertEqual(len(ALL_TROPHY_PEDESTALS), 12)

        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = LearningPackManager(base_dir=tmpdir)
            initial_coins = mgr.profile["coins"]
            self.assertGreaterEqual(initial_coins, 200)

            # 1. Cycle avatar
            av = mgr.cycle_avatar()
            self.assertEqual(av["id"], "cyber_bot")
            self.assertEqual(mgr.profile["avatar_idx"], 1)

            # 2. Buy a decoration in the Coin Shop
            res_buy = mgr.buy_or_toggle_shop_item("gold_hull", lang="en")
            self.assertTrue(res_buy["ok"])
            self.assertIn("gold_hull", mgr.profile["unlocked_decorations"])
            self.assertEqual(mgr.profile["coins"], initial_coins - 100)

            # 3. Record Daily Missions progress
            mgr.record_daily_progress("dm_ask_lumi")
            self.assertGreater(mgr.profile["coins"], initial_coins - 100)

            # 4. Record Lab Activity & Sandbox Analytics
            mgr.record_lab_activity("moon_lander", add_seconds=12.0, add_run=True)
            self.assertGreaterEqual(mgr.profile["lab_time_seconds"]["moon_lander"], 12)
            mgr.record_sandbox_run(passed=False, error_snippet="SyntaxError: invalid syntax")
            self.assertIn("Python Syntax / Indentation", mgr.profile["sandbox_stats"]["struggled_concepts"])

    def test_pack4_stem_and_wave_pcm_synthesis(self):
        import io
        import struct
        import tempfile
        import wave
        from workbench.pack_manager import LearningPackManager, LEARNING_PACKS, PACK_ORDER
        from workbench.labs.wave_physics import WavePhysicsLab
        from workbench.audio_feedback import play_wav_bytes

        os.environ["SYNAPSE_HEADLESS_TEST"] = "1"
        self.assertIn("pack_4_science_stem", PACK_ORDER)
        p4_labs = {lv["lab_id"] for lv in LEARNING_PACKS["pack_4_science_stem"]["kid_levels"]}
        self.assertEqual(
            p4_labs,
            {"atom_physics", "fractal_explorer", "lsystem_plant", "cellular_automata", "wave_physics"},
        )

        # Verify upgrading through Pack 1 -> 2 -> 3 -> 4 preserves trophies
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = LearningPackManager(base_dir=tmpdir)
            mgr.award_badge("m1_moon_gravity", points=100, stars=3)
            for _ in range(3):
                res = mgr.upgrade_to_next_pack()
            self.assertEqual(res["new_pack_id"], "pack_4_science_stem")
            self.assertIn("m1_moon_gravity", mgr.profile["earned_badges"])

        # Verify real WAV/PCM audio synthesis: constructive is loud, destructive (180 deg) is silent
        lab = WavePhysicsLab()
        lab.update_param("preset", "constructive")
        wav_on = lab.synthesize_audio_clip(duration_sec=0.1, sample_rate=8000)
        self.assertTrue(wav_on.startswith(b"RIFF"))
        self.assertEqual(wav_on[8:12], b"WAVE")
        with wave.open(io.BytesIO(wav_on), "rb") as wf:
            frames_on = wf.readframes(wf.getnframes())
            pcm_on = struct.unpack("<" + "h" * (len(frames_on) // 2), frames_on)
            self.assertGreater(max(abs(s) for s in pcm_on), 10000)

        lab.update_param("preset", "destructive")
        wav_off = lab.synthesize_audio_clip(duration_sec=0.1, sample_rate=8000)
        with wave.open(io.BytesIO(wav_off), "rb") as wf:
            frames_off = wf.readframes(wf.getnframes())
            pcm_off = struct.unpack("<" + "h" * (len(frames_off) // 2), frames_off)
            self.assertEqual(max(abs(s) for s in pcm_off), 0)

        # Headless safety: play_wav_bytes must safely no-op and return False
        self.assertFalse(play_wav_bytes(wav_on, enabled=True))


if __name__ == "__main__":
    unittest.main()


