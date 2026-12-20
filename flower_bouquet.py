"""
Animated 3D flower bouquet
Requirements:
    pip install numpy matplotlib

Run:
    python flower_bouquet.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

PINKS = ["#ff6fae", "#ff91bd", "#e94f91", "#ffc0d8", "#f47aa9"]
LEAF = "#24734b"
LEAF_LIGHT = "#55a875"
WRAP = "#e8c9d8"
WRAP_DARK = "#b77e9c"
GOLD = "#f6d978"
CRYSTAL = "#d9f7ff"

rng = np.random.default_rng(12)


def make_bouquet():
    """Build the bouquet as colored 3D points."""
    xyz, colors, sizes = [], [], []

    def add(points, color, size=5):
        points = np.asarray(points).reshape(-1, 3)
        xyz.append(points)
        colors.extend([color] * len(points))
        sizes.extend([size] * len(points))

    # Stems
    for i in range(7):
        x = (i - 3) * 0.18
        z = np.linspace(-1.45, 0.72 + rng.uniform(-0.08, 0.08), 95)
        y = np.full_like(z, 0.03 * np.sin(i))
        xx = x * (0.82 + 0.18 * (z + 1.45) / 2.2)
        add(np.column_stack([xx, y, z]), LEAF, 3)

    # Curved leaves
    for i in range(12):
        base_x = rng.uniform(-0.62, 0.62)
        base_z = rng.uniform(-1.25, 0.25)
        direction = -1 if i % 2 else 1
        t = np.linspace(0, 1, 18)
        w = np.linspace(-1, 1, 11)
        T, W = np.meshgrid(t, w)
        length = rng.uniform(0.38, 0.68)
        center_x = base_x + direction * length * T
        center_z = base_z + 0.22 * T + 0.08 * np.sin(T * np.pi)
        width = 0.13 * np.sin(np.pi * T) * W
        leaf_points = np.stack(
            [center_x, width + 0.05 * np.sin(T * 5),
             center_z + 0.10 * np.abs(W) * np.sin(T * np.pi)],
            axis=-1
        )
        add(leaf_points, LEAF_LIGHT if i % 3 == 0 else LEAF, 4)

    # Layered rose heads
    rose_centers = [
        (-0.58, 0.00, 1.02), (-0.20, 0.02, 1.30),
        (0.22, 0.00, 1.25), (0.60, 0.02, 0.98),
        (-0.02, -0.04, 0.91), (-0.82, 0.02, 0.62),
        (0.82, 0.02, 0.62)
    ]

    for ri, (cx, cy, cz) in enumerate(rose_centers):
        for layer in range(5):
            count = 150
            theta = np.linspace(0, 2 * np.pi, count, endpoint=False)
            u = np.linspace(0, 1, 13)
            TH, U = np.meshgrid(theta, u)
            petal_count = 5 + layer
            radius = (0.055 + layer * 0.055) + 0.16 * U
            wave = np.cos(petal_count * TH + layer * 0.7)
            radius = radius * (1 + 0.15 * wave * U)
            z = 0.10 * np.sin(np.pi * U) + 0.045 * wave * U
            z += 0.025 * layer
            x = radius * np.cos(TH)
            y = radius * np.sin(TH)
            twist = 0.22 * (1 - U) * np.sin(TH * 2 + layer)
            points = np.stack([cx + x, cy + y + twist, cz + z], axis=-1)
            shade = PINKS[(ri + layer) % len(PINKS)]
            add(points, shade, 5 if layer < 3 else 4)

        a = rng.uniform(0, 2*np.pi, 75)
        r = rng.uniform(0.0, 0.075, 75)
        center = np.column_stack([
            cx + r*np.cos(a), cy + r*np.sin(a),
            cz + rng.uniform(0.03, 0.10, 75)
        ])
        add(center, "#9d315f", 7)
        pollen = center[:22].copy()
        pollen[:, 2] += 0.035
        add(pollen, GOLD, 5)

    # Layered bouquet wrapping
    for layer in range(3):
        theta = np.linspace(-np.pi * 0.92, np.pi * 0.92, 110)
        t = np.linspace(0, 1, 35)
        TH, T = np.meshgrid(theta, t)
        radius = 0.30 + 0.98 * T + layer * 0.045
        z = -0.18 - 1.08 * T + 0.05 * np.cos(TH * 2)
        x = radius * np.sin(TH) * 0.78
        y = radius * np.cos(TH) * 0.36
        add(np.stack([x, y, z], axis=-1),
            WRAP if layer != 1 else WRAP_DARK, 3)

    th = np.linspace(-np.pi * 0.92, np.pi * 0.92, 250)
    rim = np.column_stack([1.00*np.sin(th)*0.78,
                           1.00*np.cos(th)*0.36,
                           np.full_like(th, -1.22)])
    add(rim, "#fff0f7", 6)

    # Ribbon knot and tails
    knot = np.column_stack([
        rng.normal(0, 0.055, 90),
        rng.normal(-0.34, 0.035, 90),
        rng.normal(-0.88, 0.045, 90)
    ])
    add(knot, "#d45c91", 10)
    for sign in (-1, 1):
        t = np.linspace(0, 1, 90)
        tail = np.column_stack([
            sign * (0.05 + 0.34*t),
            -0.35 - 0.05*np.sin(t*np.pi),
            -0.90 - 0.38*t + 0.05*np.sin(t*2*np.pi)
        ])
        add(tail, "#e98bb5", 7)

    return np.vstack(xyz), colors, np.asarray(sizes)


def make_crystals(n=95):
    """Floating crystal-like sparkles around the flowers."""
    angle = rng.uniform(0, 2*np.pi, n)
    radius = rng.uniform(0.95, 1.65, n)
    z = rng.uniform(0.35, 1.95, n)
    x = radius * np.cos(angle)
    y = radius * np.sin(angle) * 0.55
    return np.column_stack([x, y, z]), rng.uniform(5, 18, n), rng.uniform(0, 2*np.pi, n)


points, point_colors, point_sizes = make_bouquet()
crystal_points, crystal_sizes, crystal_phase = make_crystals()

fig = plt.figure(figsize=(8, 8), facecolor="#090710")
ax = fig.add_subplot(111, projection="3d")
ax.set_facecolor("#090710")
ax.set_axis_off()
ax.set_xlim(-2.0, 2.0)
ax.set_ylim(-1.65, 1.65)
ax.set_zlim(-1.8, 2.2)
ax.view_init(elev=12, azim=-65)

bouquet = ax.scatter(
    points[:, 0], points[:, 1], points[:, 2],
    c=point_colors, s=point_sizes, alpha=0.94,
    depthshade=True, linewidths=0
)

crystals = ax.scatter(
    crystal_points[:, 0], crystal_points[:, 1], crystal_points[:, 2],
    c=CRYSTAL, marker="*", s=crystal_sizes,
    alpha=0.9, edgecolors="#ffffff", linewidths=0.35
)

sparkle_points = np.column_stack([
    rng.uniform(-1.6, 1.6, 28),
    rng.uniform(-0.8, 0.8, 28),
    rng.uniform(0.2, 2.0, 28)
])
sparkles = ax.scatter(
    sparkle_points[:, 0], sparkle_points[:, 1], sparkle_points[:, 2],
    c=GOLD, marker=".", s=14, alpha=0.65
)

ax.text2D(0.5, 0.94, "A LITTLE BOUQUET", transform=ax.transAxes,
          ha="center", color="#f8dce9", fontsize=14, family="serif")
ax.text2D(0.5, 0.90, "✦  made with love  ✦", transform=ax.transAxes,
          ha="center", color="#e8c3d5", fontsize=9, family="serif")

base_points = points.copy()
base_crystals = crystal_points.copy()
base_sparkles = sparkle_points.copy()


def rotate_y(data, angle):
    """Rotate XYZ points around the vertical Y axis."""
    c, s = np.cos(angle), np.sin(angle)
    result = data.copy()
    result[:, 0] = data[:, 0] * c + data[:, 2] * s
    result[:, 2] = -data[:, 0] * s + data[:, 2] * c
    return result


def update(frame):
    # Smooth right-left sway rather than a full spin.
    phase = frame * 2 * np.pi / 180
    sway = np.deg2rad(17) * np.sin(phase)

    p = rotate_y(base_points, sway)
    bouquet._offsets3d = (p[:, 0], p[:, 1], p[:, 2])

    cp = rotate_y(base_crystals, sway * 0.55)
    cp[:, 2] += 0.035 * np.sin(phase * 2 + crystal_phase)
    crystals._offsets3d = (cp[:, 0], cp[:, 1], cp[:, 2])
    crystals.set_sizes(crystal_sizes * (0.65 + 0.55 *
                        (0.5 + 0.5*np.sin(phase*3 + crystal_phase))))

    sp = rotate_y(base_sparkles, sway * 0.35)
    sp[:, 2] += 0.025 * np.sin(phase * 2 + np.arange(len(sp)))
    sparkles._offsets3d = (sp[:, 0], sp[:, 1], sp[:, 2])
    return bouquet, crystals, sparkles


ani = FuncAnimation(fig, update, frames=180, interval=40, blit=False)
plt.tight_layout(pad=0)
plt.show()

# To save an MP4, uncomment:
# ani.save("flower_bouquet.mp4", fps=25, dpi=160)
