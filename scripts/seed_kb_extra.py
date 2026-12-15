#!/usr/bin/env python3
"""
Seed SynapseOS Cortex Knowledge Base with:
1. Atom & Molecule Quantum Physics (Lab 8)
2. Multidisciplinary Learning Games Hub (6 Games & 105 Curriculum Questions)
"""

import os
import sqlite3
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "cortex", "knowledge", "cortex_kb.sqlite")

def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Check if entries already exist
    existing = {row[0] for row in cur.execute("SELECT slug FROM ai_fts").fetchall()}

    entries = [
        (
            "atom_molecule_quantum_physics",
            "Quantum & Chemical Dynamics",
            "atom physics molecules covalent ionic chemical bonds quantum electron shells bohr rutherford protons neutrons coulomb",
            "⚛️ Atom & Molecule Physics (Quantum & Chemical Dynamics Lab)",
            "A fast 2D physics simulation of Rutherford-Bohr atomic shells and chemical bonds. Electrons orbit in quantized energy levels (K, L, M shells) around a nucleus of packed protons and neutrons. Atoms attract and repel via Coulomb electrostatic forces and Lennard-Jones core repulsion to form stable molecules like H2O, CO2, CH4, and NaCl.",
            "Electrostatic Coulomb force: F = (k * q1 * q2) / r^2. Repulsive Pauli exclusion potential: V(r) = 4 * epsilon * (sigma/r)^12. Orbital angular momentum quantization: L = n * h_bar. Bond energy release: Delta E < 0 indicates exothermic stable molecular formation.",
            json.dumps({
                "temperature_k": 298.0,
                "coulomb_factor": 1.0,
                "bond_threshold": 70.0,
                "electron_speed": 1.2,
                "pop_atoms": 6,
                "target_molecule": 0
            }),
            "from workbench.labs.atom_physics import AtomPhysicsLab\nlab = AtomPhysicsLab()\nlab.update_param('temperature_k', 320.0)\nstats = lab.fast_forward_generations(10)\nprint('Synthesized molecules:', stats['molecules_formed'])",
            "If atoms bounce away without bonding, lower temperature_k or increase bond_threshold. For ionic bonds like NaCl, ensure Coulomb factor is at least 1.0."
        ),
        (
            "multidisciplinary_learning_games_hub",
            "K-12 Gamified EdTech",
            "learning games math quest word voyage geo explorer time traveler science explorer adventure odyssey bilingual curriculum",
            "🎮 Multidisciplinary Learning Games Hub (6 Educational Games)",
            "A distraction-free, 100% offline educational game suite covering 5 core disciplines (Math Quest, Word Voyage, Geo Explorer, Time Traveler, Science Explorer) plus a 5-chamber RPG dungeon quest (Adventure Odyssey). Features 105 curriculum-aligned bilingual questions (EN/FR) with instant Socratic hints and combo streak multipliers.",
            "Pedagogical spacing & mastery tracking: Accuracy = (Total Correct / Total Answered) * 100%. Score formula: Points = 100 + (Combo - 1) * 25. Micro-pathing adapts challenge level based on consecutive failure / success streaks via Lumi tutor.",
            json.dumps({
                "disciplines": 5,
                "total_questions": 105,
                "questions_per_subject": 21,
                "bilingual": True,
                "languages": ["en", "fr"],
                "gamification": ["combos", "stars", "badges", "coins", "dungeon_gems"]
            }),
            "from workbench.learning_games import LearningGamesEngine\nengine = LearningGamesEngine(lang='en')\nengine.select_game('math')\nq = engine.get_current_question()\nres = engine.submit_answer(q['correct_idx'])\nprint('Correct:', res['is_correct'], 'Points:', res['points_earned'])",
            "Use engine.get_summary_metrics() to inspect student progress. Progress automatically syncs to LearningPackManager and student_profile.json on every answer."
        ),
        (
            "fractal_mandelbrot_julia_math",
            "Complex Dynamics & Fractal Geometry",
            "fractal mandelbrot julia complex numbers escape time smooth colouring chaos zoom self similar hausdorff",
            "🌀 Lab 9: Fractal Explorer (Mandelbrot & Julia Sets)",
            "An offline real-time complex plane explorer rendering the Mandelbrot set and Julia sets. Points c = a + bi are iterated using z_{n+1} = z_n^2 + c starting at z_0 = 0 (Mandelbrot) or fixed c (Julia). Points whose modulus stays bounded (|z| <= 2) belong to the set and are drawn black, while escaping orbits are coloured smoothly by escape speed.",
            "Complex quadratic map: z_{n+1} = z_n^2 + c. Escape condition: |z_n|^2 = x_n^2 + y_n^2 > 4. Smooth iteration count: nu = n + 1 - log2(log2(|z_n|)). Main cardioid optimization: q*(q + (x - 1/4)) <= y^2 / 4.",
            json.dumps({
                "preset_idx": 0,
                "max_iter": 80,
                "palette_idx": 0,
                "zoom_level": 0.0,
                "julia_re": -0.73,
                "julia_im": 0.19
            }),
            "from workbench.labs.fractal_explorer import FractalExplorerLab\nlab = FractalExplorerLab()\nlab.update_param('preset', 'seahorse')\nlab.update_param('max_iter', 120)\nstats = lab.fast_forward_generations(5)\nprint('Avg throughput (Mpix/s):', stats['avg_mpix_per_sec'])",
            "Use higher max_iter (120-240) when zooming deep into Seahorse Valley to resolve delicate spiral filaments. Left-click zooms in at cursor; right-click zooms out."
        ),
        (
            "lsystem_plant_botanical_fractals",
            "Formal Grammars & Botanical Fractals",
            "lsystem l-system lindenmayer plant tree fern koch snowflake sierpinski dragon curve turtle graphics botany",
            "🌿 Lab 10: L-System Plant Generator (Botanical Fractals)",
            "An offline parallel string-rewriting lab simulating Aristid Lindenmayer's 1968 botanical grammars. Starting from an axiom string, rewriting rules expand every symbol simultaneously each generation. A turtle-graphics stack ([ push / ] pop) turns symbols F, G, +, - into branching fractal trees, ferns, bushes, Koch snowflakes, and Dragon curves.",
            "Exponential string growth: S_n = apply(rules, S_{n-1}). Koch Curve Hausdorff dimension: D = log(4) / log(3) ≈ 1.2619 (infinite perimeter with finite enclosed area 8/5). Golden Ratio branch scaling: length_decay ≈ 0.618.",
            json.dumps({
                "preset_idx": 0,
                "iterations": 4,
                "angle": 25.7,
                "length": 8.0,
                "length_decay": 0.90,
                "palette_idx": 0
            }),
            "from workbench.labs.lsystem_plant import LSystemPlantLab\nlab = LSystemPlantLab()\nlab.update_param('preset', 'fern_frond')\nlab.update_param('iterations', 5)\nstats = lab.get_telemetry()\nprint('Segments:', stats['n_segments'], 'Length:', stats['lstring_len'])",
            "Keep iterations <= 6 for branched trees/ferns to prevent exponential string blow-up on 2009 CPUs; Dragon Curve supports up to 8 iterations cleanly."
        ),
        (
            "cellular_automata_conway_wolfram",
            "Artificial Life & Complexity Science",
            "cellular automata conway game of life glider gosper pulsar acorn wolfram rule 30 90 110 turing complete emergence",
            "🧬 Lab 11: Cellular Automata (Conway's Life & Wolfram 1D Rules)",
            "An offline emergent complexity & artificial life simulator implementing both 2D Conway's Game of Life (B3/S23: birth on 3 neighbors, survival on 2 or 3) and Wolfram's 1D elementary cellular automata (Rules 30, 90, 110). Includes classic patterns like Glider Fleet, Gosper Glider Gun, Pulsar, and Acorn Methuselah.",
            "2D Life rule B3/S23: cell becomes alive iff live neighbors == 3, survives iff neighbors in {2, 3}. 1D Rule 90: c_new = c_left XOR c_right (generates Sierpinski Triangle). Both 2D Life and 1D Rule 110 are Turing-complete.",
            json.dumps({
                "preset_idx": 1,
                "grid_cols": 48,
                "rule_1d": 90,
                "density": 0.30,
                "wrap_edges": 1,
                "palette_idx": 0
            }),
            "from workbench.labs.cellular_automata import CellularAutomataLab\nlab = CellularAutomataLab()\nlab.update_param('preset', 'gosper_gun')\nstats = lab.fast_forward_generations(30)\nprint('Alive:', stats['alive_count'], 'Peak:', stats['best_ever'])",
            "Click directly on the 2D canvas to spawn a 5-cell Glider at cursor coordinates. Switch grid_cols to 32 for ultra-fast simulation on 2007 CPUs."
        ),
        (
            "wave_acoustics_fourier_physics",
            "Wave Mechanics, Acoustics & Signal Processing",
            "wave acoustics interference constructive destructive beats standing wave fourier harmonics sound physics phase",
            "🌊 Lab 12: Wave & Acoustics Physics (Interference, Beats & Fourier)",
            "An offline real-time wave mechanics and acoustics lab demonstrating the superposition principle y(x,t) = y1(x,t) + y2(x,t). Students test constructive interference (0 deg phase), active noise cancellation (180 deg antiphase), acoustic beats (f_beat = |f1 - f2|), standing waves on strings, and Fourier square-wave synthesis from odd harmonics.",
            "Superposition: y = y1 + y2. Beat frequency: f_beat = |f1 - f2|. Speed-wavelength relation: v = f * lambda. Fourier square wave expansion: (4/pi) * sum_{k=0} sin((2k+1)*w*t) / (2k+1).",
            json.dumps({
                "preset_idx": 2,
                "freq1": 4.0,
                "freq2": 4.6,
                "phase_deg": 0.0,
                "amp2": 1.0,
                "harmonics": 1
            }),
            "from workbench.labs.wave_physics import WavePhysicsLab\nlab = WavePhysicsLab()\nlab.update_param('preset', 'destructive')\nstats = lab.fast_forward_generations(5)\nprint('Peak Amplitude:', stats['peak_amplitude'])",
            "Click the canvas to shift phase by +45 deg (watch 180 deg flatten noise to 0!). Set freq2 = -freq1 to freeze a standing wave."
        )
    ]

    added = 0
    for entry in entries:
        slug = entry[0]
        if slug in existing:
            print(f"Slug already exists: {slug}")
            continue

        cur.execute("""
            INSERT INTO ai_fts (slug, paradigm, keywords, title, layman_guide, math_and_theory, hyperparameters_json, code_template, debugging_tips)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, entry)
        added += 1
        print(f"Added to ai_fts: {slug}")

    conn.commit()
    conn.close()
    print(f"Done! Seeded {added} new knowledge entries into cortex_kb.sqlite.")

if __name__ == "__main__":
    seed()
