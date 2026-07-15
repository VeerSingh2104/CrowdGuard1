"""
risk.py
CrowdGuard Risk Assessment Engine
"""

from camera.config import HALL_AREA, MAX_CAPACITY


def clamp(value, minimum=0, maximum=100):
    return max(minimum, min(value, maximum))


def calculate_risk(
    people_count,
    fast_mover_ratio,
    flow_consistency,
    growth_rate
):
    """
    Returns:
    {
        density,
        occupancy,
        panic_index,
        risk,
        recommendation
    }
    """

    # -------------------------------
    # Basic Metrics
    # -------------------------------

    density = people_count / HALL_AREA
    occupancy = (people_count / MAX_CAPACITY) * 100

    # -------------------------------
    # Density Component
    # Assume 1 person/m² = 100%
    # -------------------------------

    density_score = clamp(density * 100)

    # -------------------------------
    # Fast Movement Component
    # Already 0-100
    # -------------------------------

    movement_score = clamp(fast_mover_ratio)

    # -------------------------------
    # Flow Consistency
    # Already 0-100
    # -------------------------------

    flow_score = clamp(flow_consistency)

    # -------------------------------
    # Growth Component
    # 5 new people/frame = 100
    # -------------------------------

    growth_score = clamp(abs(growth_rate) * 20)

    # -------------------------------
    # Weighted Panic Index
    # -------------------------------

    panic_index = (
        density_score * 0.30 +
        movement_score * 0.30 +
        flow_score * 0.20 +
        growth_score * 0.20
    )

    panic_index = round(clamp(panic_index), 2)

    # -------------------------------
    # Risk Classification
    # -------------------------------

    if panic_index < 25:

        risk = "SAFE"

        recommendation = "Normal Monitoring"

    elif panic_index < 50:

        risk = "MODERATE"

        recommendation = "Increase Surveillance"

    elif panic_index < 75:

        risk = "HIGH"

        recommendation = "Open Additional Exit"

    else:

        risk = "CRITICAL"

        recommendation = "Immediate Evacuation"

    return {

        "density": round(density, 2),

        "occupancy": round(occupancy, 1),

        "panic_index": panic_index,

        "risk": risk,

        "recommendation": recommendation

    }