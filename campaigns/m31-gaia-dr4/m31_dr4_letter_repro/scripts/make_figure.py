"""Figure 1 of the Letter.

Left : heliocentric proper-motion plane of M31 with this measurement in its two quasar frames,
       published values, and circles of constant transverse speed at 785 kpc.
Right: cumulative distribution of the minimum Milky Way-M31 distance within 10 Gyr for the
       orbit ensembles, with the 20 kpc close-passage threshold.

Usage (from the package root):
    python -I -X utf8 scripts/make_figure.py [--orbits outputs/orbits] [--out figures]
Input : outputs/pm_dr4_local.json, outputs/pm_dr4_crf4.json, data/literature.json and the
        per-draw vectors compact_<tag>.npz (from run_orbits.py, or the copies in expected/orbits).
Output: figures/fig1_pm_orbits.pdf
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--outputs", default="outputs")
ap.add_argument("--orbits", default="")
ap.add_argument("--data", default="data")
ap.add_argument("--out", default="figures")
a = ap.parse_args()
orb = a.orbits or os.path.join(a.outputs, "orbits")
os.makedirs(a.out, exist_ok=True)

GREY, BLUE, ORANGE, GREEN, INK = "#9AA0A6", "#3D8FC4", "#E08A1E", "#5F7A52", "#1B1D21"
PT = 1 / 72.27
W = 508.0 * PT  # text width of the two-column MNRAS page
plt.rcdefaults()
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "TeX Gyre Termes", "STIXGeneral"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "legend.frameon": False, "axes.linewidth": 0.6, "lines.linewidth": 1.0,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.minor.visible": True, "ytick.minor.visible": True, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.minor.size": 1.5, "ytick.minor.size": 1.5, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.minor.width": 0.4, "ytick.minor.width": 0.4, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42, "ps.fonttype": 42,
    "figure.constrained_layout.use": True})

with open(os.path.join(a.outputs, "pm_dr4_local.json")) as fh:
    B = json.load(fh)["samples"]["Blue"]
with open(os.path.join(a.outputs, "pm_dr4_crf4.json")) as fh:
    C = json.load(fh)["Blue"]
with open(os.path.join(a.data, "literature.json")) as fh:
    L = json.load(fh)

fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 0.53 * W), gridspec_kw=dict(width_ratios=[0.86, 1.0]))

# ---------------- left: proper-motion plane ----------------
th = np.linspace(0, 2 * np.pi, 400)
ang = np.radians(-75)
for v in (50, 100, 150, 200):
    r = v / m.K
    ax.plot(m.SUN[0] + r * np.cos(th), m.SUN[1] + r * np.sin(th), color=GREY, lw=0.5, ls=":")
    ax.text(m.SUN[0] + r * np.cos(ang), m.SUN[1] + r * np.sin(ang),
            f"{v} km s$^{{-1}}$" if v == 200 else f"{v}", color=INK, fontsize=6.3, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.8))
ax.plot(*m.SUN, marker="+", color=INK, ms=6, mew=0.8, ls="none")
ax.text(m.SUN[0] - 0.5, m.SUN[1] + 5.0, r"$V_{\rm t}=0$", fontsize=6.5, color=INK, ha="center")


def asym(key):
    e = {}
    for c in ("pmra", "pmdec"):
        up, lo = L[key][c + "_stat"]
        if c + "_sys" in L[key]:
            up, lo = np.hypot(up, L[key][c + "_sys"][0]), np.hypot(lo, L[key][c + "_sys"][1])
        e[c] = [[lo], [up]]
    return e


def sym(key):
    return L[key]["pmra"], L[key]["pmdec"], L[key]["pmra_err"], L[key]["pmdec_err"]


x, y, ex, ey = sym("salomon21_corrected")
ax.errorbar(x, y, xerr=ex, yerr=ey, marker="s", mfc="white", mec=GREY, ecolor=GREY, color=GREY, ms=4, lw=0.7,
            ls="none", label="Salomon et al. (2021), EDR3")
x, y, ex, ey = sym("wu25_dr3")
ax.errorbar(x, y, xerr=ex, yerr=ey, marker="^", mfc="white", mec=GREY, ecolor=GREY, color=GREY, ms=4.5, lw=0.7,
            ls="none", label="Wu et al. (2025), DR3")
for key, mk, col, lab in (("gaia26_full", "D", GREEN, "Gaia Collaboration (2026), full"),
                          ("gaia26_red", "v", GREEN, "Gaia Collaboration (2026), red"),
                          ("gaia26_blue", "D", GREEN, "Gaia Collaboration (2026), blue")):
    e = asym(key)
    ax.errorbar(L[key]["pmra"], L[key]["pmdec"], xerr=e["pmra"], yerr=e["pmdec"], marker=mk,
                mfc=GREEN if key == "gaia26_full" else "white", mec=col, ecolor=col, color=col, ms=4.2, lw=0.7,
                ls="none", label=lab, zorder=3)
ax.errorbar(B["corr_pmra"], B["corr_pmdec"], xerr=B["corr_pmra_err"], yerr=B["corr_pmdec_err"], marker="o",
            color=ORANGE, mec=INK, mew=0.5, ecolor=ORANGE, ms=5.5, lw=1.3, ls="none",
            label="This work, local quasars", zorder=5)
ax.errorbar(C["corr_pmra"], C["corr_pmdec"], xerr=C["corr_pmra_err"], yerr=C["corr_pmdec_err"], marker="s",
            color=BLUE, mec=INK, mew=0.5, ecolor=BLUE, ms=5.0, lw=1.3, ls="none",
            label="This work, Gaia-CRF4", zorder=4)
ax.set_xlim(-5, 80); ax.set_ylim(-92, 8); ax.set_aspect("equal", adjustable="box")
ax.set_xlabel(r"$\mu_{\alpha*}$ ($\mu$as yr$^{-1}$)"); ax.set_ylabel(r"$\mu_{\delta}$ ($\mu$as yr$^{-1}$)")
fig.legend(*ax.get_legend_handles_labels(), loc="outside upper left", ncols=2, fontsize=6.3, handletextpad=0.3,
           columnspacing=1.0, labelspacing=0.35, borderaxespad=0.2)
ax.text(0.03, 0.96, "(a)", transform=ax.transAxes, va="top")

# ---------------- right: minimum distance ----------------
RUNS = (("EDR3_S25", GREY, "--", "EDR3 (Salomon et al. 2021)"),
        ("DR4local_S25", ORANGE, "-", "DR4, local quasars"),
        ("DR4crf4_S25", BLUE, (0, (5, 1.5)), "DR4, Gaia-CRF4"),
        ("GC26full_S25", GREEN, "-.", "DR4, Gaia Collaboration (2026), full"))
grid = np.logspace(0, 3.2, 500)
for tag, col, ls, lab in RUNS:
    fn = os.path.join(orb, f"compact_{tag}.npz")
    if not os.path.exists(fn):
        continue
    r = np.sort(np.load(fn)["rmin"])
    cdf = np.searchsorted(r, grid, side="right") / len(r)
    f20 = 100 * np.mean(r < 20)
    bx.plot(grid, 100 * cdf, color=col, ls=ls, lw=1.2,
            label=f"{lab}: {f20:.0f} per cent" if f20 >= 1 else f"{lab}: {f20:.1f} per cent")
bx.axvline(20, color=INK, lw=0.5, ls=":")
bx.text(21.5, 3, "20 kpc", fontsize=6.5, rotation=90, va="bottom")
bx.set_xscale("log"); bx.set_xlim(1, 1500); bx.set_ylim(0, 100)
bx.set_xlabel(r"Minimum MW$-$M31 distance within 10 Gyr (kpc)")
bx.set_ylabel("Cumulative fraction of orbits (per cent)")
fig.legend(*bx.get_legend_handles_labels(), loc="outside upper right", ncols=1, fontsize=6.3, handletextpad=0.5,
           labelspacing=0.35, borderaxespad=0.2, title="M31 motion in the orbits: fraction below 20 kpc",
           title_fontsize=6.3, alignment="left")
bx.text(0.03, 0.96, "(b)", transform=bx.transAxes, va="top")

dst = os.path.join(a.out, "fig1_pm_orbits.pdf")
fig.savefig(dst)
print("wrote", dst)
