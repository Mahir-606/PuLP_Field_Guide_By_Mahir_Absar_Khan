"""Generate the book's figures as SVG (text converted to paths)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, FancyArrowPatch, Circle, FancyBboxPatch
from pathlib import Path

OUT = Path(__file__).parent / "content" / "figs"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    "svg.fonttype": "path", "font.family": "Inter", "font.size": 8.5,
    "axes.edgecolor": "#8a96a3", "axes.labelcolor": "#16202b", "xtick.color": "#5b6670",
    "ytick.color": "#5b6670", "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.7,
})
NAVY, TEAL, AMBER, CORAL, INK, MUTED = "#12324a", "#1f7a6d", "#d48a19", "#c2412d", "#16202b", "#8a96a3"


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.04, transparent=True)
    plt.close(fig)


def lp2d(name, cons, obj, opt, xlim, ylim, labels, optlabel, levels, xl="x₁", yl="x₂",
         lattice=False, ip_opt=None, figsize=(4.6, 3.4)):
    """cons: list of (a, b, c, label) meaning a*x + b*y <= c."""
    fig, ax = plt.subplots(figsize=figsize)
    xs = np.linspace(0, xlim, 400)
    # feasible polygon by sampling grid
    from itertools import combinations
    lines = [(a, b, c) for a, b, c, _ in cons] + [(-1, 0, 0), (0, -1, 0)]
    pts = []
    for (a1, b1, c1), (a2, b2, c2) in combinations(lines, 2):
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-9:
            continue
        x = (c1 * b2 - c2 * b1) / det
        y = (a1 * c2 - a2 * c1) / det
        if all(a * x + b * y <= c + 1e-7 for a, b, c in lines):
            pts.append((x, y))
    cx, cy = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
    pts.sort(key=lambda p: np.arctan2(p[1] - cy, p[0] - cx))
    ax.add_patch(Polygon(pts, closed=True, fc="#2bb3a3", alpha=0.18, ec=TEAL, lw=1.3))
    for (a, b, c, lab), (lx, ly) in zip(cons, labels):
        if abs(b) > 1e-9:
            ax.plot(xs, (c - a * xs) / b, color=NAVY, lw=1)
        else:
            ax.axvline(c / a, color=NAVY, lw=1)
        ax.text(lx, ly, lab, color=NAVY, fontsize=7.5)
    for k, lev in enumerate(levels):
        ax.plot(xs, (lev - obj[0] * xs) / obj[1], color=AMBER, lw=0.9 if k < len(levels) - 1 else 1.6,
                ls="--" if k < len(levels) - 1 else "-", alpha=0.55 + 0.45 * (k == len(levels) - 1))
    if lattice:
        for i in range(int(xlim) + 1):
            for j in range(int(ylim) + 1):
                if all(a * i + b * j <= c + 1e-9 for a, b, c, _ in cons):
                    ax.plot(i, j, "o", ms=2.6, color=NAVY, alpha=0.7)
    for (x, y) in pts:
        ax.plot(x, y, "o", ms=3.2, color=TEAL)
    ax.plot(*opt, "o", ms=8, color=AMBER, mec="white", mew=1.2, zorder=5)
    ax.annotate(optlabel, opt, xytext=(10, 8), textcoords="offset points", fontsize=8, color=INK,
                fontweight="bold")
    if ip_opt:
        ax.plot(*ip_opt, "s", ms=7, color=CORAL, mec="white", mew=1, zorder=6)
        ax.annotate("best integer point", ip_opt, xytext=(8, -14), textcoords="offset points",
                    fontsize=7.5, color=CORAL)
    ax.set_xlim(0, xlim); ax.set_ylim(0, ylim)
    ax.set_xlabel(xl); ax.set_ylabel(yl)
    save(fig, name)


def e01():
    lp2d("e01", [(4, 3, 240, "carpentry: 4x₁ + 3x₂ ≤ 240"), (2, 1, 100, "painting: 2x₁ + x₂ ≤ 100")],
         (70, 50), (30, 40), 62, 92, [(1.5, 83), (36, 18)], "optimum (30, 40)\nprofit = 4100",
         [1500, 2800, 4100], xl="tables  x₁", yl="chairs  x₂")


def ch1_region():
    lp2d("ch1_region", [(1, 1, 8, "x + y ≤ 8"), (1, 3, 18, "x + 3y ≤ 18"), (1, 0, 6.5, "x ≤ 6.5")],
         (3, 4), (3, 5), 9, 7.2, [(0.3, 7.4), (0.3, 6.25), (6.6, 6.6)], "LP optimum (3, 5)",
         [8, 18, 29], xl="x", yl="y", lattice=False)


def ch1_ip():
    lp2d("ch1_ip", [(6, 4, 24, "6x + 4y ≤ 24"), (1, 2, 6, "x + 2y ≤ 6")],
         (5, 4), (3, 1.5), 6.4, 4.6, [(0.15, 4.25), (3.9, 1.25)], "LP optimum (3, 1.5), z = 21",
         [8, 14, 21], xl="x", yl="y", lattice=True, ip_opt=(4, 0))


def ch1_bnb():
    fig, ax = plt.subplots(figsize=(5.2, 2.7))
    ax.axis("off")
    nodes = {
        "root": (0.5, 0.86, "root: LP relaxation\nx = 3, y = 1.5\nbound z = 21"),
        "L": (0.28, 0.48, "branch y ≤ 1\nx = 3.33, y = 1\nbound z = 20.67"),
        "R": (0.76, 0.48, "branch y ≥ 2\nx = 2, y = 2\ninteger, z = 18"),
        "LL": (0.12, 0.1, "branch x ≤ 3\nx = 3, y = 1\ninteger, z = 19"),
        "LR": (0.44, 0.1, "branch x ≥ 4\nx = 4, y = 0\ninteger, z = 20 ★"),
    }
    for a, b in [("root", "L"), ("root", "R"), ("L", "LL"), ("L", "LR")]:
        ax.annotate("", xy=nodes[b][:2], xytext=nodes[a][:2],
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, shrinkA=22, shrinkB=22))
    cols = {"root": NAVY, "L": NAVY, "R": MUTED, "LL": MUTED, "LR": AMBER}
    for k, (x, y, t) in nodes.items():
        ax.text(x, y, t, ha="center", va="center", fontsize=7, color="white",
                bbox=dict(boxstyle="round,pad=0.45", fc=cols[k], ec="none"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    save(fig, "ch1_bnb")


def ch1_gap():
    fig, ax = plt.subplots(figsize=(4.8, 2.4))
    t = np.linspace(0, 60, 300)
    ub = 100 + 40 * np.exp(-t / 9)
    inc = np.where(t < 4, np.nan, 100 - 30 * np.exp(-(t - 4) / 7))
    ax.plot(t, ub, color=NAVY, lw=1.5, label="best bound (from LP relaxations)")
    ax.plot(t, inc, color=AMBER, lw=1.5, label="incumbent (best integer solution found)")
    ax.fill_between(t, inc, ub, color="#2bb3a3", alpha=0.15)
    ax.text(14, 106, "gap", color=TEAL, fontsize=8, fontweight="bold")
    ax.set_xlabel("solver time (seconds)"); ax.set_ylabel("objective (maximize)")
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax.set_ylim(60, 145)
    save(fig, "ch1_gap")


if __name__ == "__main__":
    for f in [e01, ch1_region, ch1_ip, ch1_bnb, ch1_gap]:
        f()
    print("figures done")
