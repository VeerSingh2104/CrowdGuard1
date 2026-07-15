"""
tracker.py
CrowdGuard Movement Analysis
"""

import math

from camera.config import (
    CALM_THRESHOLD,
    WALKING_THRESHOLD,
    FAST_THRESHOLD
)

previous_positions = {}
previous_count = 0


def calculate_tracking_metrics(results):

    global previous_positions
    global previous_count

    current_positions = {}

    total_speed = 0
    tracked_people = 0

    fast_movers = 0
    people_count = 0

    left = 0
    right = 0
    up = 0
    down = 0

    for result in results:

        if result.boxes.id is None:
            continue

        ids = result.boxes.id.int().cpu().tolist()
        boxes = result.boxes.xyxy.cpu().tolist()

        people_count += len(ids)

        for track_id, box in zip(ids, boxes):

            x1, y1, x2, y2 = box

            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2

            current_positions[track_id] = (center_x, center_y)

            if track_id in previous_positions:

                old_x, old_y = previous_positions[track_id]

                dx = center_x - old_x
                dy = center_y - old_y

                distance = math.sqrt(dx**2 + dy**2)

                # Normalize movement based on person size
                box_height = max((y2 - y1), 1)

                normalized_distance = distance / box_height

                total_speed += normalized_distance
                tracked_people += 1

                if normalized_distance > (FAST_THRESHOLD / 100):
                    fast_movers += 1

                # ---------------- Direction ----------------

                if abs(dx) > abs(dy):

                    if dx > 5:
                        right += 1

                    elif dx < -5:
                        left += 1

                else:

                    if dy > 5:
                        down += 1

                    elif dy < -5:
                        up += 1

    previous_positions = current_positions

    growth_rate = people_count - previous_count
    previous_count = people_count

    # ---------------- Average Speed ----------------

    if tracked_people == 0:
        average_speed = 0
    else:
        average_speed = total_speed / tracked_people

    # ---------------- Movement Status ----------------

    if average_speed < (CALM_THRESHOLD / 100):
        movement_status = "CALM"
        movement_score = 10

    elif average_speed < (WALKING_THRESHOLD / 100):
        movement_status = "WALKING"
        movement_score = 35

    elif average_speed < (FAST_THRESHOLD / 100):
        movement_status = "FAST"
        movement_score = 70

    else:
        movement_status = "PANIC"
        movement_score = 100

    # ---------------- Fast Mover Ratio ----------------

    if people_count > 0:
        fast_mover_ratio = round((fast_movers / people_count) * 100, 1)
    else:
        fast_mover_ratio = 0

    # ---------------- Direction ----------------

    directions = {
        "LEFT": left,
        "RIGHT": right,
        "UP": up,
        "DOWN": down
    }

    flow_direction = max(directions, key=directions.get)

    if directions[flow_direction] == 0:
        flow_direction = "STATIONARY"

    dominant = max(directions.values())

    if people_count > 0:
        flow_consistency = round((dominant / people_count) * 100, 1)
    else:
        flow_consistency = 0

    # ---------------- Panic Status ----------------

    panic_status = "NORMAL"

    if (
        fast_mover_ratio > 50 and
        flow_consistency > 60
    ):
        panic_status = "POSSIBLE"

    if (
        fast_mover_ratio > 70 and
        flow_consistency > 75 and
        people_count > 5
    ):
        panic_status = "PANIC"

    # ---------------- Return ----------------

    return {

        "people_count": people_count,

        "average_speed": round(average_speed, 3),

        "fast_movers": fast_movers,

        "fast_mover_ratio": fast_mover_ratio,

        "growth_rate": growth_rate,

        "movement_status": movement_status,

        "movement_score": movement_score,

        "flow_direction": flow_direction,

        "flow_consistency": flow_consistency,

        "panic_status": panic_status,

        "left": left,

        "right": right,

        "up": up,

        "down": down

    }