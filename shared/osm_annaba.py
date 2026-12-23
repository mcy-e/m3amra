"""Build Annaba instances from OpenStreetMap places and roads."""

import json
import math
import random

import networkx as nx
import osmnx as ox

from .generator import SEED, CAPACITY, generate_noisy_addresses, save_checked
from .logger import get_logger
from .models import Depot, Customer, Vehicle, RoadEdge, Instance

log = get_logger("osm")

BBOX = (7.43, 36.76, 7.85, 36.95)
DEPOT_POINT = (36.9025, 7.7597)
SIZES = [5, 8, 10, 12, 15, 20, 50, 100]

PLACE_TAGS = {
    "amenity": ["pharmacy", "post_office", "hospital", "clinic", "bank", "school", "university"],
    "shop": ["supermarket", "mall", "bakery"],
}

SPEEDS = {
    "motorway": 90, "trunk": 70, "primary": 45, "secondary": 40,
    "tertiary": 35, "residential": 25,
}
DEFAULT_SPEED = 20
TRAFFIC_FACTOR = 1.25
STD_RATIO = 0.15


def load_roads():
    """Download the drivable roads and add minutes to each segment."""
    log.info("downloading roads")
    graph = ox.graph_from_bbox(BBOX, network_type="drive")

    for _, _, data in graph.edges(data=True):
        kind = data["highway"]
        if isinstance(kind, list):
            kind = kind[0]
        speed = SPEEDS.get(kind.removesuffix("_link"), DEFAULT_SPEED)
        data["minutes"] = data["length"] / 1000 / speed * 60 * TRAFFIC_FACTOR

    return ox.truncate.largest_component(graph, strongly=True)


def load_places():
    """Return named places as (name, lat, lon)."""
    log.info("downloading places")
    features = ox.features_from_bbox(BBOX, PLACE_TAGS)

    places = {}
    for _, row in features.iterrows():
        name = row.get("name:fr")
        if not isinstance(name, str):
            name = row.get("name")
        if not isinstance(name, str):
            continue
        point = row.geometry.representative_point()
        places[name] = (name, point.y, point.x)

    return [places[name] for name in sorted(places)]


def road_edges(graph, nodes, rng):
    """Fastest road time per pair, averaged over both directions."""
    times = [nx.single_source_dijkstra_path_length(graph, n, weight="minutes") for n in nodes]

    edges = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            minutes = (times[i][nodes[j]] + times[j][nodes[i]]) / 2
            std = minutes * STD_RATIO * rng.uniform(0.7, 1.3)
            edges.append(RoadEdge(i, j, round(minutes, 2), round(std, 2)))
    return edges


def build_instance(graph, places, n_customers, seed):
    """Sample places and add random orders."""
    rng = random.Random(seed)
    chosen = rng.sample(places, n_customers)
    lat0, lon0 = DEPOT_POINT

    customers = []
    for i, (name, lat, lon) in enumerate(chosen, 1):
        start = float(rng.randint(8, 15))
        customers.append(Customer(
            id=i,
            x=round((lon - lon0) * 111.32 * math.cos(math.radians(lat0)), 3),
            y=round((lat - lat0) * 110.57, 3),
            address=name,
            time_window=(start, start + rng.randint(2, 4)),
            weight=rng.randint(1, 10),
            value=rng.randint(5, 50),
        ))

    n_vehicles = max(1, math.ceil(sum(c.weight for c in customers) / CAPACITY))
    vehicles = [Vehicle(i, CAPACITY, 8.0) for i in range(n_vehicles)]

    lats = [lat0] + [p[1] for p in chosen]
    lons = [lon0] + [p[2] for p in chosen]
    nodes = [int(n) for n in ox.distance.nearest_nodes(graph, lons, lats)]

    return Instance(
        seed=seed,
        depot=Depot(0, 0.0, 0.0),
        customers=customers,
        vehicles=vehicles,
        edges=road_edges(graph, nodes, rng),
        metadata={"source": "OpenStreetMap contributors", "xy_unit": "km", "time_unit": "minutes"},
    )


if __name__ == "__main__":
    graph = load_roads()
    places = load_places()
    log.info(f"{len(places)} named places found")

    for n in SIZES:
        if n <= len(places):
            save_checked(build_instance(graph, places, n, SEED), f"data/annaba_n{n}.json")
        else:
            log.warning(f"not enough places for n={n}")

    names = [name for name, _, _ in places]
    with open("data/annaba_noisy_addresses.json", "w", encoding="utf-8") as f:
        json.dump(generate_noisy_addresses(names, SEED), f, indent=2, ensure_ascii=False)
    log.info("data/annaba_noisy_addresses.json saved")