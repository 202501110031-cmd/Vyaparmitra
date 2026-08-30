"""
Population and demographic estimation service (Feature 2).
Heuristic demographic model based on settlement clusters, radial area density, and census proxies.
"""
import math


def calculate_estimated_population(settlements_count: int, radius_km: float) -> dict:
    """
    Estimates population within the radius based on settlement clusters and radial density heuristics.
    Always returns with transparent estimation labeling and data year.
    """
    avg_per_settlement = 1100
    settlement_based_pop = settlements_count * avg_per_settlement

    # Radial area fallback density (~350 persons/sq km for semi-urban/rural Indian average)
    area_sq_km = math.pi * (radius_km ** 2)
    baseline_density_pop = int(area_sq_km * 350)

    final_population = max(settlement_based_pop, baseline_density_pop)

    return {
        "estimated_population": final_population,
        "data_year": 2024,
        "label": "Estimated Population (Census/Spatial Proxy)"
    }
