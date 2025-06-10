# Ballistic Trajectory Simulator

A physics-based 2D ballistic trajectory simulator built in Python. Models projectile motion with aerodynamic drag, wind deflection, and configurable projectile profiles using Euler numerical integration.

## Overview

This simulator models the flight path of ballistic projectiles by numerically solving the equations of motion at each timestep. It accounts for real-world factors including aerodynamic drag (using the Cd drag coefficient model) and horizontal wind, producing accurate trajectory data for multiple projectile types.

## Features

- **Physics Engine** — Euler numerical integration with configurable timestep (default: 1ms)
- **Aerodynamic Drag** — Drag force computed as `F = 0.5 * Cd * ρ * A * v²` relative to air
- **Wind Modeling** — Horizontal wind vector applied as velocity offset against drag calculation
- **Multiple Projectile Profiles** — Rifle bullet, artillery shell, mortar round, and subsonic missile
- **Trajectory Visualization** — Matplotlib plots of flight paths and range comparisons
- **Wind Effect Analysis** — Side-by-side comparison of wind speed impact on range

## Physics Model

```
Equations of Motion (per timestep dt):

  ax = -drag_force_x / mass
  ay = -g + (-drag_force_y / mass)

  vx += ax * dt
  vy += ay * dt
  x  += vx * dt
  y  += vy * dt

Drag Force:
  F_drag = 0.5 * Cd * ρ_air * A * v_relative²
  Direction: opposite to velocity relative to air mass
```

## Projectile Profiles

| Projectile | Mass | Diameter | Cd | Muzzle Velocity |
|---|---|---|---|---|
| Rifle Bullet (5.56mm) | 4g | 5.65mm | 0.295 | 940 m/s |
| Artillery Shell (155mm) | 43kg | 155mm | 0.350 | 827 m/s |
| Mortar Round (81mm) | 4.1kg | 81mm | 0.400 | 300 m/s |
| Subsonic Missile | 100kg | 340mm | 0.200 | 300 m/s |

## Sample Output (45° launch, 10 m/s tailwind)

| Projectile | Range | Max Altitude | Time of Flight |
|---|---|---|---|
| Rifle Bullet | 2.58 km | 1,295 m | 31.8 s |
| Artillery Shell | 15.48 km | 6,195 m | 70.0 s |
| Mortar Round | 3.53 km | 1,214 m | 31.2 s |
| Subsonic Missile | 5.54 km | 1,680 m | 36.9 s |

## Installation

```bash
git clone https://github.com/Farrakhanbm/ballistic-trajectory-simulator.git
cd ballistic-trajectory-simulator
pip install numpy matplotlib
python simulator.py
```

## Usage

```python
from simulator import simulate, plot_comparison

# Simulate a single projectile
result = simulate("artillery_shell", angle_deg=45, wind_speed=10.0)
print(f"Range: {result['range']/1000:.2f} km")

# Compare all projectiles
results = [simulate(key, 45, wind_speed=0) for key in PROJECTILES]
plot_comparison(results, angle_deg=45)
```

## Configuring Custom Projectiles

Add entries to the `PROJECTILES` dict in `simulator.py`:

```python
"custom_round": {
    "label": "Custom Round",
    "mass": 10.0,           # kg
    "diameter": 0.10,       # m
    "drag_coeff": 0.30,     # Cd
    "muzzle_velocity": 500, # m/s
    "color": "#FF6B6B",
}
```

## Tech Stack

- Python 3.x
- NumPy — numerical computation
- Matplotlib — trajectory visualization

## Author

Farrakhan Muhammad — [github.com/Farrakhanbm](https://github.com/Farrakhanbm)
