"""
Ballistic Trajectory Simulator
--------------------------------
Simulates 2D projectile motion with:
  - Aerodynamic drag (Cd model)
  - Wind deflection
  - Configurable projectile profiles
  - Euler numerical integration

Author: Farrakhan Muhammad
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
GRAVITY = 9.81          # m/s²
AIR_DENSITY = 1.225     # kg/m³ (sea level, 15°C)
DT = 0.001              # timestep in seconds (smaller = more accurate)


# ──────────────────────────────────────────────
# Projectile Profiles
# ──────────────────────────────────────────────
PROJECTILES = {
    "rifle_bullet": {
        "label": "Rifle Bullet (5.56mm)",
        "mass": 0.004,          # kg  (~62 grain)
        "diameter": 0.00565,    # m
        "drag_coeff": 0.295,    # Cd (spitzer bullet)
        "muzzle_velocity": 940, # m/s
        "color": "#E63946",
    },
    "artillery_shell": {
        "label": "Artillery Shell (155mm)",
        "mass": 43.0,           # kg
        "diameter": 0.155,      # m
        "drag_coeff": 0.35,
        "muzzle_velocity": 827, # m/s
        "color": "#2A9D8F",
    },
    "mortar_round": {
        "label": "Mortar Round (81mm)",
        "mass": 4.1,            # kg
        "diameter": 0.081,      # m
        "drag_coeff": 0.40,
        "muzzle_velocity": 300, # m/s
        "color": "#E9C46A",
    },
    "missile": {
        "label": "Subsonic Missile",
        "mass": 100.0,          # kg
        "diameter": 0.34,       # m
        "drag_coeff": 0.20,     # streamlined
        "muzzle_velocity": 300, # m/s
        "color": "#457B9D",
    },
}


# ──────────────────────────────────────────────
# Core Simulation
# ──────────────────────────────────────────────
def cross_sectional_area(diameter):
    """Returns frontal area of a cylindrical projectile (m²)."""
    return np.pi * (diameter / 2) ** 2


def drag_acceleration(vx, vy, mass, Cd, area, wind_x=0.0):
    """
    Computes drag deceleration vector.
    Drag force = 0.5 * Cd * rho * A * v^2
    Direction: opposite to velocity relative to air.
    """
    rel_vx = vx - wind_x   # velocity relative to air
    rel_vy = vy

    speed_rel = np.sqrt(rel_vx**2 + rel_vy**2)
    if speed_rel == 0:
        return 0.0, 0.0

    drag_force = 0.5 * Cd * AIR_DENSITY * area * speed_rel**2
    drag_mag = drag_force / mass

    ax_drag = -drag_mag * (rel_vx / speed_rel)
    ay_drag = -drag_mag * (rel_vy / speed_rel)

    return ax_drag, ay_drag


def simulate(projectile_key, angle_deg, wind_speed=0.0, max_range=None):
    """
    Runs the trajectory simulation using Euler integration.

    Parameters:
        projectile_key : str   — key from PROJECTILES dict
        angle_deg      : float — launch angle in degrees
        wind_speed     : float — horizontal wind (m/s, positive = tailwind)
        max_range      : float — optional x cutoff in meters

    Returns:
        dict with arrays: x, y, t, vx, vy, and summary stats
    """
    p = PROJECTILES[projectile_key]
    mass = p["mass"]
    Cd = p["drag_coeff"]
    area = cross_sectional_area(p["diameter"])
    v0 = p["muzzle_velocity"]

    angle_rad = np.radians(angle_deg)
    vx = v0 * np.cos(angle_rad)
    vy = v0 * np.sin(angle_rad)
    x, y = 0.0, 0.0
    t = 0.0

    xs, ys, ts, vxs, vys = [x], [y], [t], [vx], [vy]

    while y >= 0:
        ax_drag, ay_drag = drag_acceleration(vx, vy, mass, Cd, area, wind_x=wind_speed)

        ax = ax_drag
        ay = -GRAVITY + ay_drag

        vx += ax * DT
        vy += ay * DT
        x += vx * DT
        y += vy * DT
        t += DT

        xs.append(x)
        ys.append(y)
        ts.append(t)
        vxs.append(vx)
        vys.append(vy)

        if max_range and x > max_range:
            break

    xs, ys = np.array(xs), np.array(ys)

    return {
        "x": xs,
        "y": ys,
        "t": np.array(ts),
        "vx": np.array(vxs),
        "vy": np.array(vys),
        "max_height": float(np.max(ys)),
        "range": float(xs[-1]),
        "time_of_flight": float(t),
        "label": p["label"],
        "color": p["color"],
    }


# ──────────────────────────────────────────────
# Visualization
# ──────────────────────────────────────────────
def plot_comparison(results, angle_deg, wind_speed=0.0, save_path=None):
    """Plots trajectory comparison for multiple projectiles."""
    fig, axes = plt.subplots(2, 1, figsize=(13, 9))
    fig.patch.set_facecolor("#0D1117")

    for ax in axes:
        ax.set_facecolor("#161B22")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white")
        ax.yaxis.label.set_color("white")
        ax.title.set_color("white")
        for spine in ax.spines.values():
            spine.set_edgecolor("#30363D")

    ax1, ax2 = axes

    patches = []
    for r in results:
        ax1.plot(r["x"] / 1000, r["y"], color=r["color"], linewidth=1.8, alpha=0.9)
        patches.append(mpatches.Patch(color=r["color"], label=r["label"]))

    ax1.set_xlabel("Range (km)", fontsize=11)
    ax1.set_ylabel("Altitude (m)", fontsize=11)
    ax1.set_title(
        f"Ballistic Trajectories  |  Launch Angle: {angle_deg}°  |  Wind: {wind_speed} m/s",
        fontsize=13, fontweight="bold", pad=10
    )
    ax1.axhline(0, color="#30363D", linewidth=1)
    ax1.legend(handles=patches, facecolor="#21262D", labelcolor="white", fontsize=9, loc="upper right")
    ax1.grid(True, color="#21262D", linewidth=0.5)

    # Summary table as bar chart
    labels = [r["label"].split("(")[0].strip() for r in results]
    ranges_km = [r["range"] / 1000 for r in results]
    colors = [r["color"] for r in results]

    bars = ax2.barh(labels, ranges_km, color=colors, alpha=0.85, height=0.5)
    ax2.set_xlabel("Maximum Range (km)", fontsize=11)
    ax2.set_title("Range Comparison", fontsize=12, fontweight="bold")
    ax2.grid(True, axis="x", color="#21262D", linewidth=0.5)

    for bar, r in zip(bars, results):
        ax2.text(
            bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
            f"{r['range']/1000:.1f} km  |  Max Alt: {r['max_height']:.0f} m  |  ToF: {r['time_of_flight']:.1f}s",
            va="center", color="white", fontsize=8.5
        )

    plt.tight_layout(pad=2.5)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"Saved: {save_path}")
    else:
        plt.show()

    plt.close()


def plot_wind_effect(projectile_key, angle_deg, wind_speeds, save_path=None):
    """Shows how wind speed affects trajectory for one projectile."""
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#0D1117")
    ax.set_facecolor("#161B22")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_edgecolor("#30363D")

    cmap = plt.cm.RdYlGn
    colors = [cmap(i / (len(wind_speeds) - 1)) for i in range(len(wind_speeds))]

    for wind, color in zip(wind_speeds, colors):
        r = simulate(projectile_key, angle_deg, wind_speed=wind)
        label = f"Wind: {wind:+.0f} m/s  →  Range: {r['range']/1000:.2f} km"
        ax.plot(r["x"] / 1000, r["y"], color=color, linewidth=1.8, label=label)

    ax.set_xlabel("Range (km)", fontsize=11)
    ax.set_ylabel("Altitude (m)", fontsize=11)
    ax.set_title(
        f"Wind Effect on {PROJECTILES[projectile_key]['label']}  |  Launch Angle: {angle_deg}°",
        fontsize=13, fontweight="bold"
    )
    ax.axhline(0, color="#30363D", linewidth=1)
    ax.legend(facecolor="#21262D", labelcolor="white", fontsize=9)
    ax.grid(True, color="#21262D", linewidth=0.5)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        print(f"Saved: {save_path}")
    else:
        plt.show()
    plt.close()


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
if __name__ == "__main__":
    LAUNCH_ANGLE = 45
    WIND = 10.0  # m/s tailwind

    print("=" * 55)
    print("  BALLISTIC TRAJECTORY SIMULATOR")
    print(f"  Launch Angle : {LAUNCH_ANGLE}°")
    print(f"  Wind Speed   : {WIND} m/s (tailwind)")
    print("=" * 55)

    results = []
    for key in PROJECTILES:
        r = simulate(key, LAUNCH_ANGLE, wind_speed=WIND)
        results.append(r)
        print(f"\n{r['label']}")
        print(f"  Range          : {r['range']/1000:.2f} km")
        print(f"  Max Altitude   : {r['max_height']:.1f} m")
        print(f"  Time of Flight : {r['time_of_flight']:.2f} s")

    print("\nGenerating trajectory comparison plot...")
    plot_comparison(results, LAUNCH_ANGLE, WIND, save_path="/mnt/user-data/outputs/trajectory_comparison.png")

    print("Generating wind effect plot (artillery shell)...")
    plot_wind_effect(
        "artillery_shell", 45,
        wind_speeds=[-20, -10, 0, 10, 20],
        save_path="/mnt/user-data/outputs/wind_effect.png"
    )

    print("\nDone.")
