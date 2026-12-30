
#? Held-Karp TSP dp impl for task C5.

from typing import Any

#& Helpers

def _validate_matrix(dist_matrix: list[list[float]]) -> int:

    #* Matrix must be square.
    n_cities = len(dist_matrix)
    if any(len(row) != n_cities for row in dist_matrix):
        raise ValueError("dist_matrix must be square")
    return n_cities

def _is_visited(mask: int, city: int) -> bool:

    #* Each city owns one binary digit of mask; odd after dividing means visited.
    return (mask // 2 ** city) % 2 == 1

#& Public Algorithms

def held_karp_tsp(dist_matrix: list[list[float]]) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
    Solve TSP exactly with Held-Karp DP, starting and ending at city 0.

    Returns:
        ((best_cost, tour), metrics); (inf, []) if no tour exists.
    """

    n_cities = _validate_matrix(dist_matrix)
    metrics: dict[str, Any] = {"algorithm": "held_karp_tsp", "n_cities": n_cities, "states_computed": 0, "transitions": 0}
    if n_cities == 0:
        return (0.0, []), metrics
    if n_cities == 1:
        return (0.0, [0, 0]), metrics

    memo: dict[tuple[int, int], float] = {}
    next_choice: dict[tuple[int, int], int] = {}
    full_mask = 2 ** n_cities - 1

    def _solve(city: int, mask: int) -> float:

        #* Cheapest way to visit the cities not in mask from here, then go home to 0.
        if mask == full_mask:
            return dist_matrix[city][0]

        state = (city, mask)
        if state in memo:
            return memo[state]

        best = float("inf")
        for next_city in range(1, n_cities):
            if _is_visited(mask, next_city):
                continue
            metrics["transitions"] += 1
            cost = dist_matrix[city][next_city] + _solve(next_city, mask + 2 ** next_city)
            if cost < best:
                best = cost
                next_choice[state] = next_city

        memo[state] = best
        return best

    #* mask = 1 means only city 0 is visited.
    best_cost = _solve(0, 1)
    metrics["states_computed"] = len(memo)

    if best_cost == float("inf"):
        return (float("inf"), []), metrics

    #* Follow the saved choices forward to rebuild the tour.
    tour = [0]
    city, mask = 0, 1
    while mask != full_mask:
        city = next_choice[(city, mask)]
        tour.append(city)
        mask += 2 ** city
    tour.append(0)

    return (float(best_cost), tour), metrics