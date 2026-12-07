from collections import deque
import time
from typing import Dict, List, Optional, Tuple

# 11 first-level administrative divisions of Armenia (10 marzer + Yerevan)
VARIABLES: List[str] = [
    "SH",  # Shirak
    "LO",  # Lori
    "TV",  # Tavush
    "AG",  # Aragatsotn
    "KT",  # Kotayk (Central Hub, degree 6)
    "GH",  # Gegharkunik
    "AR",  # Armavir
    "YV",  # Yerevan
    "AT",  # Ararat
    "VD",  # Vayots Dzor
    "SY",  # Syunik
]

REGION_NAMES: Dict[str, str] = {
    "SH": "Shirak",
    "LO": "Lori",
    "TV": "Tavush",
    "AG": "Aragatsotn",
    "KT": "Kotayk",
    "GH": "Gegharkunik",
    "AR": "Armavir",
    "YV": "Yerevan",
    "AT": "Ararat",
    "VD": "Vayots Dzor",
    "SY": "Syunik",
}

# 20 shared border edges (planar constraint graph, average degree = 3.64)
EDGES: List[Tuple[str, str]] = [
    ("SH", "LO"), ("SH", "AG"),
    ("LO", "TV"), ("LO", "AG"), ("LO", "KT"),
    ("TV", "KT"), ("TV", "GH"),
    ("AG", "AR"), ("AG", "KT"), ("AG", "YV"),
    ("AR", "YV"), ("AR", "AT"),
    ("YV", "KT"), ("YV", "AT"),
    ("KT", "GH"), ("KT", "AT"),
    ("GH", "AT"), ("GH", "VD"),
    ("AT", "VD"),
    ("VD", "SY"),
]

# Tightly constrained K4 hub augmentation: {KT, YV, AT, AG} forms a 4-clique (UNSAT for k=3)
K4_AUGMENTED_EDGES: List[Tuple[str, str]] = EDGES + [("AG", "AT")]


def build_neighbors(variables: List[str], edges: List[Tuple[str, str]]) -> Dict[str, List[str]]:
    neighbors: Dict[str, List[str]] = {v: [] for v in variables}
    for u, v in edges:
        if v not in neighbors[u]:
            neighbors[u].append(v)
        if u not in neighbors[v]:
            neighbors[v].append(u)
    return neighbors


def ac3(
    domains: Dict[str, List[str]],
    neighbors: Dict[str, List[str]],
    counter: Dict[str, int],
) -> bool:
    """Enforce arc consistency across all directed neighbor arcs (xi, xj)."""
    queue = deque((xi, xj) for xi in domains for xj in neighbors[xi])

    while queue:
        xi, xj = queue.popleft()
        revised = False
        new_domain: List[str] = []

        for val_i in domains[xi]:
            supported = False
            for val_j in domains[xj]:
                counter["checks"] += 1
                if val_j != val_i:
                    supported = True
                    break
            if supported:
                new_domain.append(val_i)
            else:
                revised = True

        if revised:
            domains[xi] = new_domain
            if not domains[xi]:
                return False
            for xk in neighbors[xi]:
                if xk != xj:
                    queue.append((xk, xi))

    return True


def select_unassigned_variable(
    variables: List[str],
    assignment: Dict[str, str],
    domains: Dict[str, List[str]],
    neighbors: Dict[str, List[str]],
    use_mrv: bool,
    use_degree: bool,
) -> str:
    """Select the next unassigned variable using MRV and/or Degree heuristics."""
    unassigned = [v for v in variables if v not in assignment]
    if not use_mrv and not use_degree:
        return unassigned[0]

    def key_fn(v: str) -> Tuple[int, int]:
        mrv_score = len(domains[v]) if use_mrv else 0
        deg_score = -sum(1 for nb in neighbors[v] if nb not in assignment) if use_degree else 0
        return (mrv_score, deg_score)

    return min(unassigned, key=key_fn)


def order_domain_values(
    var: str,
    assignment: Dict[str, str],
    domains: Dict[str, List[str]],
    neighbors: Dict[str, List[str]],
    use_lcv: bool,
    counter: Dict[str, int],
) -> List[str]:
    """Order candidate colors using Least Constraining Value (LCV) if enabled."""
    values = list(domains[var])
    if not use_lcv:
        return values

    def conflicts_caused(val: str) -> int:
        conflicts = 0
        for nb in neighbors[var]:
            if nb not in assignment:
                for nb_val in domains[nb]:
                    counter["checks"] += 1
                    if nb_val == val:
                        conflicts += 1
        return conflicts

    return sorted(values, key=conflicts_caused)


def is_consistent(
    var: str,
    val: str,
    assignment: Dict[str, str],
    neighbors: Dict[str, List[str]],
    counter: Dict[str, int],
) -> bool:
    """Check if assigning val to var violates any constraint with assigned neighbors."""
    for nb in neighbors[var]:
        if nb in assignment:
            counter["checks"] += 1
            if assignment[nb] == val:
                return False
    return True


def solve_csp(
    variables: List[str],
    edges: List[Tuple[str, str]],
    colors: List[str],
    use_ac3: bool = True,
    use_mrv: bool = True,
    use_degree: bool = True,
    use_lcv: bool = True,
    use_fc: bool = True,
) -> Tuple[Optional[Dict[str, str]], Dict[str, int]]:
    """Solve map coloring CSP with configurable inference and ordering heuristics."""
    neighbors = build_neighbors(variables, edges)
    domains: Dict[str, List[str]] = {v: list(colors) for v in variables}
    counter: Dict[str, int] = {"checks": 0, "backtracks": 0}

    if use_ac3 and not ac3(domains, neighbors, counter):
        return None, counter

    assignment: Dict[str, str] = {}

    def backtrack(curr_domains: Dict[str, List[str]]) -> Optional[Dict[str, str]]:
        if len(assignment) == len(variables):
            return dict(assignment)

        var = select_unassigned_variable(
            variables, assignment, curr_domains, neighbors, use_mrv, use_degree
        )

        for val in order_domain_values(var, assignment, curr_domains, neighbors, use_lcv, counter):
            if is_consistent(var, val, assignment, neighbors, counter):
                assignment[var] = val
                next_domains = {k: list(v) for k, v in curr_domains.items()}
                next_domains[var] = [val]

                wiped_out = False
                if use_fc:
                    for nb in neighbors[var]:
                        if nb not in assignment and val in next_domains[nb]:
                            counter["checks"] += 1
                            next_domains[nb].remove(val)
                            if not next_domains[nb]:
                                wiped_out = True
                                break

                if not wiped_out:
                    result = backtrack(next_domains)
                    if result is not None:
                        return result

                del assignment[var]
                counter["backtracks"] += 1

        return None

    solution = backtrack(domains)
    return solution, counter


def verify_coloring(solution: Optional[Dict[str, str]], edges: List[Tuple[str, str]]) -> bool:
    """Verify that every border edge connects two regions with distinct colors."""
    if solution is None:
        return False
    return all(solution[u] != solution[v] for u, v in edges)


if __name__ == "__main__":
    configs = [
        ("Chronological BT",       dict(use_ac3=False, use_mrv=False, use_degree=False, use_lcv=False, use_fc=False)),
        ("BT + MRV + Degree",      dict(use_ac3=False, use_mrv=True,  use_degree=True,  use_lcv=False, use_fc=False)),
        ("FC + MRV + Degree",      dict(use_ac3=False, use_mrv=True,  use_degree=True,  use_lcv=False, use_fc=True)),
        ("AC-3 + FC + MRV + LCV",  dict(use_ac3=True,  use_mrv=True,  use_degree=True,  use_lcv=True,  use_fc=True)),
    ]

    palette_4 = ["Red", "Green", "Blue", "Yellow"]
    palette_3 = ["Red", "Green", "Blue"]

    print("=== Experiment 1: Armenia Map Coloring (11 Regions, 20 Borders, k = 4) ===")
    print(f"{'Configuration':<24} | {'Status':<6} | {'Valid':<5} | {'Checks':>7} | {'Backtracks':>10} | {'Time (ms)':>9}")
    print("-" * 76)
    sample_solution = None
    for name, opts in configs:
        t0 = time.perf_counter()
        sol, stats = solve_csp(VARIABLES, EDGES, palette_4, **opts)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        if sol is not None and sample_solution is None:
            sample_solution = sol
        status = "SAT" if sol is not None else "UNSAT"
        valid = str(verify_coloring(sol, EDGES))
        print(f"{name:<24} | {status:<6} | {valid:<5} | {stats['checks']:>7} | {stats['backtracks']:>10} | {elapsed_ms:>9.3f}")

    if sample_solution:
        print("\nValid 4-Coloring Assignment:")
        for code in VARIABLES:
            print(f"  {code} ({REGION_NAMES[code]:<12}): {sample_solution[code]}")

    print("\n=== Experiment 2: Tightened Kotayk-Ararat Hub (K4 Clique, k = 3, UNSAT) ===")
    print(f"{'Configuration':<24} | {'Status':<6} | {'Checks':>7} | {'Backtracks':>10} | {'Time (ms)':>9}")
    print("-" * 68)
    for name, opts in configs:
        t0 = time.perf_counter()
        sol, stats = solve_csp(VARIABLES, K4_AUGMENTED_EDGES, palette_3, **opts)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        status = "SAT" if sol is not None else "UNSAT"
        print(f"{name:<24} | {status:<6} | {stats['checks']:>7} | {stats['backtracks']:>10} | {elapsed_ms:>9.3f}")