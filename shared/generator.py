"""Seeded random instance generator."""

import json
import math
import random

from .io_utils import save_instance, load_instance, travel_minutes
from .logger import get_logger
from .models import Depot, Customer, Vehicle, RoadEdge, Instance

log = get_logger("generator")

SEED = 23
SIZES = [5, 8, 10, 12, 15, 20, 100, 1000, 10000]
CAPACITY = 25
NEIGHBORS = 4

STREETS = [
    "Savanna Central Avenue", "Boulevard Tundratown", "Rue Sahara Square",
    "Rainforest District Road", "Little Rodentia Street", "Marsh Market Avenue",
]

ABBREVIATIONS = {
    "Boulevard": "Bd", "Avenue": "Av", "Rue": "R.", "Route": "Rte", "Cite": "Cte",
    "Universite": "Univ.", "Universitaire": "Univ.", "Pharmacie": "Phie",
    "Street": "St", "Road": "Rd", "District": "Dist.",
}


def make_edge(a, b, rng):

    """Link two nodes with a travel time and its uncertainty."""
    
    time = round(travel_minutes(a, b), 2)
    std = round(time * rng.uniform(0.05, 0.2), 2)
    return RoadEdge(a.id, b.id, time, std)


def nearest_pairs(nodes):
    
    """Pick links: nearest neighbors plus a spanning tree."""

    n = len(nodes)

    def dist(i, j):
        """Straight-line distance between two nodes."""
        return math.dist((nodes[i].x, nodes[i].y), (nodes[j].x, nodes[j].y))

    pairs = set()
    for i in range(n):
        close = sorted((j for j in range(n) if j != i), key=lambda j: dist(i, j))
        pairs.update(tuple(sorted((i, j))) for j in close[:NEIGHBORS])

    best = {j: (dist(0, j), 0) for j in range(1, n)}
    while best:
        i = min(best, key=lambda j: best[j][0])
        pairs.add(tuple(sorted((i, best.pop(i)[1]))))
        for j in best:
            if dist(i, j) < best[j][0]:
                best[j] = (dist(i, j), i)

    return sorted(pairs)


def make_edges(nodes, rng):

    """Build complete, sparse or empty edges depending on n."""
    
    n = len(nodes) - 1

    if n >= 10000:
        log.warning(f"n={n}: no edges stored")
        return []
    if n <= 20:
        log.debug(f"n={n}: complete graph")
        return [make_edge(a, b, rng) for i, a in enumerate(nodes) for b in nodes[i + 1:]]

    log.debug(f"n={n}: sparse graph")
    return [make_edge(nodes[i], nodes[j], rng) for i, j in nearest_pairs(nodes)]


def make_instance(points, seed, rng, metadata):

    """Add orders, vehicles and edges to a list of (x, y, address)."""
    
    depot = Depot(0, 0.0, 0.0)

    customers = []
    for i, (x, y, address) in enumerate(points, 1):
        start = float(rng.randint(8, 15))
        customers.append(Customer(
            id=i, x=x, y=y, address=address,
            time_window=(start, start + rng.randint(2, 4)),
            weight=rng.randint(1, 10),
            value=rng.randint(5, 50),
        ))

    total = sum(c.weight for c in customers)
    n_vehicles = max(1, math.ceil(total / CAPACITY))
    vehicles = [Vehicle(i, CAPACITY, 8.0) for i in range(n_vehicles)]

    edges = make_edges([depot] + customers, rng)
    return Instance(seed=seed, depot=depot, customers=customers, vehicles=vehicles,
                    edges=edges, metadata=metadata)


def generate_instance(n_customers, seed):
 
    """Create a random instance in a 30 x 30 km square."""
 
    rng = random.Random(seed)
    points = [
        (round(rng.uniform(-15, 15), 3), round(rng.uniform(-15, 15), 3),
         f"{rng.randint(1, 200)} {rng.choice(STREETS)}")
        for _ in range(n_customers)
    ]
    metadata = {"source": "random", "xy_unit": "km", "time_unit": "minutes"}
    return make_instance(points, seed, rng, metadata)


def add_typo(text, rng):

    """Apply one random typo."""

    i = rng.randrange(len(text) - 1)
    kind = rng.choice(["swap", "delete", "double", "replace"])

    if kind == "swap":
        return text[:i] + text[i + 1] + text[i] + text[i + 2:]
    if kind == "delete":
        return text[:i] + text[i + 1:]
    if kind == "double":
        return text[:i] + text[i] + text[i:]
    return text[:i] + rng.choice("abcdefghijklmnopqrstuvwxyz") + text[i + 1:]


def generate_noisy_addresses(base_addresses, seed):
    
    """Pair each address with an abbreviated, misspelled version."""

    rng = random.Random(seed)
    result = []

    for original in base_addresses:
        words = [ABBREVIATIONS.get(w, w) if rng.random() < 0.7 else w for w in original.split()]
        noisy = " ".join(words)
        for _ in range(rng.randint(1, 2)):
            noisy = add_typo(noisy, rng)
        result.append({"original": original, "noisy": noisy})

    return result


def save_checked(instance, path):
    """Save, reload and compare."""
    save_instance(instance, path)
    if load_instance(path) != instance:
        log.error(f"{path}: reload does not match")
        raise ValueError(path)
    log.info(f"{path} saved ({len(instance.edges)} edges)")


if __name__ == "__main__":
    for n in SIZES:
        save_checked(generate_instance(n, SEED), f"data/instance_n{n}.json")

    base = [c.address for c in generate_instance(100, SEED).customers]
    with open("data/noisy_addresses.json", "w", encoding="utf-8") as f:
        json.dump(generate_noisy_addresses(base, SEED), f, indent=2, ensure_ascii=False)
    log.info("data/noisy_addresses.json saved")