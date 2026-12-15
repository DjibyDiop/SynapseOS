"""
SynapseOS Live Code Mirror & Standalone Python Script Generator.
Generates clean, runnable Python scripts dynamically reflecting the user's
current point-and-click slider variables across all AI labs.
"""

from typing import Dict, Any


def generate_lab_python_code(lab_id: str, params: Dict[str, float], telemetry: Dict[str, Any]) -> str:
    """Return a clean standalone Python experiment script with current slider variables injected."""
    if lab_id == "moon_lander":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: NEAT Rocket Moon Lander
Champion Fitness: {telemetry.get('best_ever', 0.0)} | Generation: {telemetry.get('generation', 1)}
"""

from workbench.labs.moon_lander import NEATMoonLanderLab

# --- 1. Point-and-Click Variables Selected in Synapse Studio ---
CONFIG = {{
    "gravity": {params.get("gravity", 1.62)},            # Lunar gravity (m/s^2)
    "wind": {params.get("wind", 0.0)},               # Crosswind force
    "fuel_capacity": {params.get("fuel_capacity", 150.0)},     # Propellant units
    "pop_size": {int(params.get("pop_size", 60))},            # Rockets per generation
    "conn_add_prob": {params.get("conn_add_prob", 0.18)},       # Synapse mutation probability
    "node_add_prob": {params.get("node_add_prob", 0.06)},       # Hidden neuron mutation probability
    "weight_mutate_power": {params.get("weight_mutate_power", 0.60)}, # Weight perturbation sigma
    "landing_bonus": {params.get("landing_bonus", 240.0)},       # Touchdown reward bonus
}}

if __name__ == "__main__":
    lab = NEATMoonLanderLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    lab.reset_generation()

    print("Evolving NEAT Moon Lander for 25 generations...")
    stats = lab.fast_forward_generations(25)
    print(f"Done! Best Fitness: {{stats['best_ever']}} | Nodes: {{stats['champion_nodes']}} | Synapses: {{stats['champion_synapses']}}")
'''

    if lab_id == "raycast_car":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: NEAT 5-Ray Lidar Self-Driving Car
Champion Fitness: {telemetry.get('best_ever', 0.0)} | Generation: {telemetry.get('generation', 1)}
"""

from workbench.labs.raycast_car import NEATRaycastCarLab

CONFIG = {{
    "sensor_range": {params.get("sensor_range", 125.0)},       # Laser raycast lookahead (px)
    "max_speed": {params.get("max_speed", 4.5)},            # Top forward velocity
    "turn_rate": {params.get("turn_rate", 0.09)},           # Steering agility (rad/frame)
    "track_width": {params.get("track_width", 40.0)},         # Road corridor half-width
    "pop_size": {int(params.get("pop_size", 40))},            # Cars per generation
    "conn_add_prob": {params.get("conn_add_prob", 0.16)},
    "node_add_prob": {params.get("node_add_prob", 0.05)},
    "weight_mutate_power": {params.get("weight_mutate_power", 0.55)},
}}

if __name__ == "__main__":
    lab = NEATRaycastCarLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    lab.reset_generation()

    stats = lab.fast_forward_generations(20)
    print(f"Self-Driving Evolution Complete! Best Score: {{stats['best_ever']}}")
'''

    if lab_id == "rl_gridworld":
        algo_name = "SARSA" if params.get("use_sarsa", 0.0) >= 0.5 else "Q-Learning"
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Tabular {algo_name} Hazard GridWorld
Episodes Trained: {telemetry.get('generation', 1)} | Goal Wins: {telemetry.get('species', 0)}
"""

from workbench.labs.rl_gridworld import RLGridWorldLab

# Bellman Update: Q(s,a) <- Q(s,a) + alpha * [r + gamma * max_a' Q(s',a') - Q(s,a)]
CONFIG = {{
    "alpha": {params.get("alpha", 0.25)},               # Learning rate
    "gamma": {params.get("gamma", 0.95)},               # Discount factor (foresight)
    "epsilon": {params.get("epsilon", 0.12)},             # Exploration rate
    "goal_reward": {params.get("goal_reward", 120.0)},        # Treasure reward
    "lava_penalty": {params.get("lava_penalty", -100.0)},      # Lava cliff penalty
    "step_penalty": {params.get("step_penalty", -1.0)},        # Step energy cost
    "wind_prob": {params.get("wind_prob", 0.05)},          # Stochastic wind chance
    "use_sarsa": {int(params.get("use_sarsa", 0.0))},              # 0=Q-Learning, 1=SARSA
}}

if __name__ == "__main__":
    lab = RLGridWorldLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(100)
    print(f"Trained 100 RL episodes! Wins: {{stats['species']}} | Best Return: {{stats['best_ever']}}")
'''

    if lab_id == "cartpole_rl":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: CartPole & Inverted Pendulum Control
Best Balance Score: {telemetry.get('best_ever', 0.0)} | Generation: {telemetry.get('generation', 1)}
"""

from workbench.labs.cartpole_rl import CartPoleLab

CONFIG = {{
    "gravity": {params.get("gravity", 9.8)},
    "pole_length": {params.get("pole_length", 0.65)},
    "force_mag": {params.get("force_mag", 11.0)},
    "wind_gust": {params.get("wind_gust", 0.15)},
    "pop_size": {int(params.get("pop_size", 35))},
    "conn_add_prob": {params.get("conn_add_prob", 0.14)},
    "node_add_prob": {params.get("node_add_prob", 0.05)},
    "weight_mutate_power": {params.get("weight_mutate_power", 0.45)},
}}

if __name__ == "__main__":
    lab = CartPoleLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    lab.reset_generation()
    stats = lab.fast_forward_generations(25)
    print(f"CartPole Evolution Complete! Best Score: {{stats['best_ever']}}")
'''

    if lab_id == "nn_playground":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Neural Network Backpropagation Playground
Classification Accuracy: {telemetry.get('best_fitness', 0.0)}% | Cross-Entropy Loss: {telemetry.get('avg_fitness', 0.0)}
"""

from workbench.labs.nn_playground import NeuralPlaygroundLab

CONFIG = {{
    "dataset_id": {int(params.get("dataset_id", 1))},          # 0=XOR, 1=Rings, 2=Moons, 3=Spiral
    "hidden_neurons": {int(params.get("hidden_neurons", 8))},      # Hidden layer width
    "learning_rate": {params.get("learning_rate", 0.18)},       # Gradient descent step size
    "l2_reg": {params.get("l2_reg", 0.001)},             # L2 weight decay
    "noise": {params.get("noise", 0.06)},               # Sample noise
}}

if __name__ == "__main__":
    lab = NeuralPlaygroundLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(50)
    print(f"MLP Training Complete! Accuracy: {{stats['best_fitness']}}% | Loss: {{stats['avg_fitness']}}")
'''

    if lab_id == "prime_attention":
        return f'''#!/usr/bin/env python3
"""
Synapse Studio Auto-Generated Experiment: PRIME Moment Sliding-Window Attention
Combines a bounded Sliding Window (W) with O(D^2) 2nd-Order Taylor Moment Recurrence.
"""
from workbench.labs.prime_attention_lab import PrimeAttentionLab

CONFIG = {{
    "window_size": {int(params.get("window_size", 64))},
    "decay": {params.get("decay", 0.9990)},
    "alpha": {params.get("alpha", 0.45)},
    "head_dim": {int(params.get("head_dim", 32))},
    "use_qk_norm": {int(params.get("use_qk_norm", 1))},
    "distractor_gap": {int(params.get("distractor_gap", 256))},
}}

if __name__ == "__main__":
    lab = PrimeAttentionLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(10)
    print(f"PRIME Sliding-Window Complete! Retention @ Gap={{CONFIG['distractor_gap']}}: {{stats['best_fitness']}}% (vs Linear ELU+1: {{stats['avg_fitness']}}%)")
    print(f"Constant O(1) State Memory: {{stats['state_kb']}} KB | C99 Throughput: {{stats['c_tokens_per_sec']}} tok/s")
'''

    if lab_id == "atom_physics":
        return f'''#!/usr/bin/env python3
"""
Synapse Studio Auto-Generated Experiment: Atom & Molecule Physics
Simulates Rutherford-Bohr electron orbits, Coulomb electrostatic attraction and molecular bonds.
"""
from workbench.labs.atom_physics import AtomPhysicsLab

CONFIG = {{
    "temperature_k": {params.get("temperature_k", 298.0)},
    "coulomb_factor": {params.get("coulomb_factor", 1.0)},
    "bond_threshold": {params.get("bond_threshold", 70.0)},
    "electron_speed": {params.get("electron_speed", 1.2)},
    "pop_atoms": {int(params.get("pop_atoms", 6))},
    "target_molecule": {int(params.get("target_molecule", 0))},
}}

if __name__ == "__main__":
    lab = AtomPhysicsLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(10)
    print(f"Atom & Molecule Synthesis Complete! Synthesized: {{stats['molecules_formed']}} | Target: {{stats['target_molecule']}}")
    print(f"Bond Energy: {{stats['bond_energy_ev']}} eV | Best Stability: {{stats['best_ever']}}%")
'''

    if lab_id == "wave_physics":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Wave & Acoustics Physics (Lab 12)
Superposition, Interference, Acoustic Beats & Fourier Harmonics.
PresetIdx: {int(params.get("preset_idx", 2))} | f1={params.get("freq1", 4.0)} | f2={params.get("freq2", 4.6)} | Phase={params.get("phase_deg", 0.0)}
"""
from workbench.labs.wave_physics import WavePhysicsLab

CONFIG = {{
    "preset_idx": {int(params.get("preset_idx", 2))},
    "freq1":      {params.get("freq1", 4.0)},
    "freq2":      {params.get("freq2", 4.6)},
    "phase_deg":  {params.get("phase_deg", 0.0)},
    "amp2":       {params.get("amp2", 1.0)},
    "harmonics":  {int(params.get("harmonics", 1))},
}}

if __name__ == "__main__":
    lab = WavePhysicsLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(30)
    print(f"Wave Physics complete! Preset: {{stats['preset_name']}} | Beat: {{stats['beat_hz']}} Hz")
    print(f"Peak Amplitude: {{stats['peak_amplitude']}} | RMS: {{stats['rms_energy']}} | Score: {{stats['best_ever']}}")
'''

    if lab_id == "cellular_automata":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Cellular Automata (Lab 11)
Conway's Game of Life (B3/S23) & Wolfram 1D Elementary Rules.
PresetIdx: {int(params.get("preset_idx", 1))} | Cols: {int(params.get("grid_cols", 48))} | Rule1D: {int(params.get("rule_1d", 90))}
"""
from workbench.labs.cellular_automata import CellularAutomataLab

CONFIG = {{
    "preset_idx":  {int(params.get("preset_idx", 1))},
    "grid_cols":   {int(params.get("grid_cols", 48))},
    "rule_1d":     {int(params.get("rule_1d", 90))},
    "density":     {params.get("density", 0.30)},
    "wrap_edges":  {int(params.get("wrap_edges", 1))},
    "palette_idx": {int(params.get("palette_idx", 0))},
}}

if __name__ == "__main__":
    lab = CellularAutomataLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(30)
    print(f"Cellular Automata complete! Preset: {{stats['preset_name']}} | Gen: {{stats['generation']}}")
    print(f"Live Cells: {{stats['alive_count']}} ({{stats['fill_pct']}}%) | Best Peak: {{stats['best_ever']}}")
'''

    if lab_id == "lsystem_plant":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: L-System Plant Generator (Lab 10)
Parallel rewriting grammar & botanical turtle-graphics fractals.
PresetIdx: {int(params.get("preset_idx", 0))} | Iterations: {int(params.get("iterations", 4))} | Angle: {params.get("angle", 25.7)}
"""
from workbench.labs.lsystem_plant import LSystemPlantLab

CONFIG = {{
    "preset_idx":   {int(params.get("preset_idx", 0))},
    "iterations":   {int(params.get("iterations", 4))},
    "angle":        {params.get("angle", 25.7)},
    "length":       {params.get("length", 8.0)},
    "length_decay": {params.get("length_decay", 0.90)},
    "palette_idx":  {int(params.get("palette_idx", 0))},
}}

if __name__ == "__main__":
    lab = LSystemPlantLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(8)
    print(f"L-System Lab complete! Preset: {{stats['preset_name']}} | Axiom: {{stats['axiom']}}")
    print(f"Segments: {{stats['n_segments']}} | L-String Length: {{stats['lstring_len']}} | Best Peak: {{stats['best_ever']}}")
'''

    if lab_id == "fractal_explorer":
        return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Fractal Explorer (Lab 9)
Renders Mandelbrot & Julia Sets with smooth escape-time colouring.
PresetIdx: {int(params.get("preset_idx", 0))} | PaletteIdx: {int(params.get("palette_idx", 0))} | MaxIter: {int(params.get("max_iter", 80))}
"""
from workbench.labs.fractal_explorer import FractalExplorerLab

CONFIG = {{
    "preset_idx":  {int(params.get("preset_idx", 0))},
    "max_iter":    {int(params.get("max_iter", 80))},
    "palette_idx": {int(params.get("palette_idx", 0))},
    "zoom_level":  {params.get("zoom_level", 0.0)},
}}

if __name__ == "__main__":
    lab = FractalExplorerLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    stats = lab.fast_forward_generations(7)
    print(f"Fractal Explorer done! Presets visited: {{stats['preset_count']}} | Palettes: {{stats['palette_count']}}")
    print(f"Best throughput: {{stats['best_ever']}} Mpix/s | Avg: {{stats['avg_mpix_per_sec']}} Mpix/s")
    print(f"Total pixels rendered: {{stats['total_pixels']:,}}")
'''

    # Swarm Ecosystem
    return f'''#!/usr/bin/env python3
"""
SynapseOS Auto-Generated Experiment: Co-Evolving Predator-Prey Swarm
Generation: {telemetry.get('generation', 1)} | Best Prey Fitness: {telemetry.get('best_ever', 0.0)}
"""

from workbench.labs.swarm_ecosystem import SwarmEcosystemLab

CONFIG = {{
    "num_prey": {int(params.get("num_prey", 35))},
    "num_predators": {int(params.get("num_predators", 4))},
    "vision_radius": {params.get("vision_radius", 85.0)},
    "prey_speed": {params.get("prey_speed", 4.0)},
    "predator_speed": {params.get("predator_speed", 4.2)},
    "food_count": {int(params.get("food_count", 28))},
    "mutation_sigma": {params.get("mutation_sigma", 0.20)},
}}

if __name__ == "__main__":
    lab = SwarmEcosystemLab()
    for k, v in CONFIG.items():
        lab.update_param(k, v)
    lab.reset_ecosystem()
    stats = lab.fast_forward_generations(15)
    print(f"Swarm Co-Evolution Complete! Top Prey Score: {{stats['best_ever']}} | Genes: {{stats.get('top_prey_genes')}}")
'''

