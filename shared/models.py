"""Data models matching the locked JSON instance schema."""

from dataclasses import dataclass, field


@dataclass
class Depot:
    """Depot location."""

    id: int
    x: float
    y: float


@dataclass
class Customer:
    """Customer delivery point."""

    id: int
    x: float
    y: float
    address: str
    time_window: tuple[float, float]
    weight: int
    value: int


@dataclass
class Vehicle:
    """Delivery vehicle."""

    id: int
    capacity: int
    max_working_hours: float


@dataclass
class RoadEdge:
    """Road network edge."""

    # JSON key "from"
    from_node: int
    # JSON key "to"
    to_node: int
    mean_travel_time: float
    std_dev: float


@dataclass
class Instance:
    """Delivery planning problem instance."""

    seed: int
    depot: Depot
    customers: list[Customer]
    vehicles: list[Vehicle]
    edges: list[RoadEdge]
    # Undirected by default
    directed: bool = False
    # 0 based IDs: depot is 0, customers are 1..n
    metadata: dict[str, object] = field(default_factory=dict)
