"""Save/load instances and build graph structures."""

import json
import math

from .models import Depot, Customer, Vehicle, RoadEdge, Instance

ROAD_FACTOR = 1.35
SPEED_KMH = 30


def travel_minutes(a, b):
   
    """Estimate the minutes between two points given in km."""
   
    return math.dist((a.x, a.y), (b.x, b.y)) * ROAD_FACTOR / SPEED_KMH * 60


def save_instance(instance, path):
   
    """Write an Instance to a JSON file."""
   
    data = {
        "seed": instance.seed,
        "directed": instance.directed,
        "depot": vars(instance.depot),
        "customers": [
            {**vars(c), "time_window": list(c.time_window),
             "weight": int(c.weight), "value": int(c.value)}
            for c in instance.customers
        ],
        "vehicles": [{**vars(v), "capacity": int(v.capacity)} for v in instance.vehicles],
        "edges": [
            {"from": e.from_node, "to": e.to_node,
             "mean_travel_time": e.mean_travel_time, "std_dev": e.std_dev}
            for e in instance.edges
        ],
        "metadata": instance.metadata,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_instance(path):
   
    """Read a JSON file into an Instance."""
   
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    return Instance(
        seed=data["seed"],
        directed=data["directed"],
        depot=Depot(**data["depot"]),
        customers=[Customer(**{**c, "time_window": tuple(c["time_window"])}) for c in data["customers"]],
        vehicles=[Vehicle(**v) for v in data["vehicles"]],
        edges=[
            RoadEdge(e["from"], e["to"], e["mean_travel_time"], e["std_dev"])
            for e in data["edges"]
        ],
        metadata=data.get("metadata", {}),
    )


def load_addresses(path):
   
    """Read the noisy address pairs."""
   
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def adjacency_list(instance):
    
    """Return {node: [(neighbor, minutes)]}, undirected."""

    adj = {i: [] for i in range(len(instance.customers) + 1)}
    for e in instance.edges:
        adj[e.from_node].append((e.to_node, e.mean_travel_time))
        adj[e.to_node].append((e.from_node, e.mean_travel_time))
    return adj


def distance_matrix(instance):

    """Return matrix[i][j] in minutes (i,j) being the minutes from node i to node j, inf when there is no direct edge."""
    
    nodes = [instance.depot] + sorted(instance.customers, key=lambda c: c.id)
    size = len(nodes)

    if not instance.edges:
        return [[travel_minutes(a, b) for b in nodes] for a in nodes]

    matrix = [[math.inf] * size for _ in range(size)]
    for i in range(size):
        matrix[i][i] = 0.0
    for e in instance.edges:
        matrix[e.from_node][e.to_node] = e.mean_travel_time
        matrix[e.to_node][e.from_node] = e.mean_travel_time
    return matrix