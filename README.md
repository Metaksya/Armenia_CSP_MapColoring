# Solving Map Coloring as a Constraint Satisfaction Problem (CSP)

**Author:** Metaksya Shahbazyan  
**Institution:** French University in Armenia (UFAR) · Université de Toulouse  
**Course:** Advanced Algorithmics (M1)  

---

## Overview

This repository contains the Python reference solver and interactive browser visualizer for the **Map Coloring Constraint Satisfaction Problem (CSP)** modeled on the **11 first-level administrative divisions of Armenia** (10 *marzer* plus Yerevan, connected by **20 shared border edges**).

### CSP Formulation
* **Variables ($X$):** 11 regions — `SH` (Shirak), `LO` (Lori), `TV` (Tavush), `AG` (Aragatsotn), `KT` (Kotayk, central hub of degree 6), `GH` (Gegharkunik), `AR` (Armavir), `YV` (Yerevan), `AT` (Ararat), `VD` (Vayots Dzor), `SY` (Syunik).
* **Domains ($D$):** $\{\text{Red}, \text{Green}, \text{Blue}, \text{Yellow}\}$ (chromatic number $\chi(G_{\text{Armenia}}) = 4$).
* **Constraints ($C$):** 20 binary inequality constraints $X_i \neq X_j$ for every pair of adjacent regions.

---

## Repository Structure

```text
.
├── index.html      # Interactive browser visualizer (step-by-step CSP solver simulation)
├── solver.py       # Pure-Python CSP solver & benchmark suite (AC-3, MRV, Degree, LCV, FC)
└── README.md       # Project documentation and setup instructions
```

*(Note: If you downloaded the HTML visualizer as `armenia_csp_visualizer.html`, rename it to `index.html` when publishing with GitHub Pages.)*

---

## Quick Start

### 1. Run the Interactive Visualizer
* **Online (GitHub Pages):** `https://<YOUR-USERNAME>.github.io/<YOUR-REPO-NAME>/`
* **Locally:** Open `index.html` directly in any modern web browser (no installation or server required).

Features included in the visualizer:
* Toggle **AC-3 Preprocessing**, **MRV**, **Degree Heuristic**, **LCV**, and **Forward Checking** independently.
* Switch between $k = 3$ and $k = 4$ colors or load graph presets (including the tightened $K_4$ hub test).
* Play, pause, scrub, or step forward one decision at a time while inspecting live domain reductions, consistency checks, and backtracks.

### 2. Run the Python Solver & Benchmarks
Requires Python 3.8+ (standard library only, no external dependencies):

```bash
python3 solver.py
```

This executes both benchmark experiments from the report:
1. **Armenia Map Coloring ($k = 4$, SAT):** Compares Chronological Backtracking, `BT + MRV + Degree`, `FC + MRV + Degree`, and `AC-3 + FC + MRV + LCV`.
2. **Tightened Kotayk–Ararat Hub ($K_4$ Clique, $k = 3$, UNSAT):** Demonstrates early failure detection via Forward Checking and MRV.